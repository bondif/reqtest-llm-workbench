"""Small, dependency-free guardrails for generated tests with embedded OpenAPI data."""
from __future__ import annotations

import ast
import json
import math
import re
from collections import Counter
from urllib.parse import urlsplit

from .retrieval import tokenize


API_SPEC_MARKER = "API specification supplied by APITestGenie example (Swagger/OpenAPI):\n"


def _resolve_ref(spec: dict, schema: dict) -> dict:
    ref = schema.get("$ref") if isinstance(schema, dict) else None
    if not isinstance(ref, str) or not ref.startswith("#/"):
        return schema if isinstance(schema, dict) else {}
    current = spec
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(current, dict) or part not in current:
            return schema
        current = current[part]
    return current if isinstance(current, dict) else schema


def _schema_summary(spec: dict, schema: dict, depth: int = 0) -> dict:
    schema = _resolve_ref(spec, schema)
    result = {}
    if schema.get("type"):
        result["type"] = schema["type"]
    if schema.get("format"):
        result["format"] = schema["format"]
    if schema.get("enum"):
        result["enum"] = schema["enum"][:12]
    if schema.get("required"):
        result["required"] = schema["required"][:30]
    if schema.get("type") == "object" and not isinstance(schema.get("properties"), dict) \
            and "additionalProperties" not in schema:
        result["schemaNote"] = "OpenAPI labels this as an object but declares no object properties."
    props = schema.get("properties")
    if isinstance(props, dict):
        result["properties"] = {}
        for name, value in list(props.items())[:30]:
            prop = _resolve_ref(spec, value)
            item = {key: prop[key] for key in ("type", "format", "enum", "maxLength") if key in prop}
            alternatives = prop.get("anyOf", prop.get("oneOf"))
            if isinstance(alternatives, list):
                choices = [_resolve_ref(spec, choice) for choice in alternatives[:8] if isinstance(choice, dict)]
                types = list(dict.fromkeys(choice.get("type") for choice in choices if choice.get("type") != "null"))
                if len(types) == 1 and "type" not in item:
                    item["type"] = types[0]
                if any(choice.get("type") == "null" for choice in choices):
                    item["nullable"] = True
                item["alternatives"] = [
                    {key: choice[key] for key in ("type", "format", "enum") if key in choice}
                    for choice in choices
                ]
            if prop.get("type") == "object" and not isinstance(prop.get("properties"), dict) \
                    and "additionalProperties" not in prop:
                item["schemaNote"] = "OpenAPI labels this as an object but declares no object properties."
            if depth < 1 and isinstance(prop.get("properties"), dict):
                item["properties"] = {
                    child_name: {key: child[key] for key in ("type", "format", "enum") if key in child}
                    or {"type": "unspecified"}
                    for child_name, child_value in list(prop["properties"].items())[:16]
                    for child in [_resolve_ref(spec, child_value)]
                }
                if prop.get("required"):
                    item["required"] = prop["required"][:20]
            result["properties"][name] = item or {"type": "object"}
    if isinstance(schema.get("items"), dict):
        item = _resolve_ref(spec, schema["items"])
        result["items"] = {key: item[key] for key in ("type", "format", "enum") if key in item}
    return result or {"type": schema.get("type", "unspecified")}


def _operation_record(spec: dict, route: str, method: str, operation: dict) -> dict:
    row = {"method": method.upper(), "path": route}
    for field in ("operationId", "summary", "description", "tags"):
        if operation.get(field):
            row[field] = operation[field] if field != "description" else str(operation[field])[:240]
    params = []
    for param in operation.get("parameters", [])[:20]:
        if not isinstance(param, dict):
            continue
        param = _resolve_ref(spec, param)
        params.append({"name": param.get("name"), "in": param.get("in"),
                       "required": param.get("required", False),
                       "schema": _schema_summary(spec, param.get("schema", {}))})
    if params:
        row["parameters"] = params
    request_body = _resolve_ref(spec, operation.get("requestBody", {}))
    content = request_body.get("content", {}) if isinstance(request_body, dict) else {}
    bodies = {}
    for media, body in list(content.items())[:2]:
        if isinstance(body, dict):
            bodies[media] = _schema_summary(spec, body.get("schema", {}))
    if bodies:
        row["requestBody"] = {"required": request_body.get("required", False), "content": bodies}
    responses = {}
    for status, response in operation.get("responses", {}).items():
        if not re.fullmatch(r"2\d\d", str(status)) or not isinstance(response, dict):
            continue
        response = _resolve_ref(spec, response)
        item = {"description": str(response.get("description", ""))[:160]}
        resp_content = response.get("content", {})
        if isinstance(resp_content, dict):
            for media, body in list(resp_content.items())[:1]:
                if isinstance(body, dict):
                    item["content"] = {media: _schema_summary(spec, body.get("schema", {}))}
                    break
        responses[str(status)] = item
    if responses:
        row["successResponses"] = responses
    error_responses = {}
    for status, response in operation.get("responses", {}).items():
        if not re.fullmatch(r"4\d\d", str(status)) or not isinstance(response, dict):
            continue
        response = _resolve_ref(spec, response)
        error_responses[str(status)] = {"description": str(response.get("description", ""))[:200]}
        if len(error_responses) >= 8:
            break
    if error_responses:
        row["errorResponses"] = error_responses
    security = operation.get("security", spec.get("security", []))
    if security:
        row["authenticationRequired"] = True
        row["security"] = security
    return row


def retrieve_openapi_operations(requirement: str, spec: dict | str, limit: int = 8,
                                max_chars: int = 14000) -> dict:
    """Retrieve a compact, requirement-relevant OpenAPI operation subset deterministically."""
    if isinstance(spec, str):
        try:
            spec = json.loads(spec)
        except json.JSONDecodeError:
            return {"servers": [], "operations": [], "warning": "OpenAPI could not be parsed."}
    if not isinstance(spec, dict):
        return {"servers": [], "operations": [], "warning": "OpenAPI could not be parsed."}
    servers = [row.get("url") for row in spec.get("servers", []) if isinstance(row, dict) and row.get("url")]
    records = []
    for route, path_item in spec.get("paths", {}).items():
        if not isinstance(path_item, dict):
            continue
        for method, operation in path_item.items():
            if method.casefold() not in {"get", "post", "put", "patch", "delete", "head", "options"} or not isinstance(operation, dict):
                continue
            records.append(_operation_record(spec, route, method, operation))
    if not records:
        return {"servers": servers, "operations": [], "warning": "OpenAPI contains no operations."}
    documents = [Counter(tokenize(json.dumps(row, ensure_ascii=False))) for row in records]
    avg_len = sum(sum(doc.values()) for doc in documents) / max(1, len(documents))
    df = Counter(token for doc in documents for token in doc)
    terms = tokenize(requirement)
    n = max(1, len(documents))
    scored = []
    for index, (record, doc) in enumerate(zip(records, documents)):
        length = sum(doc.values())
        score = 0.0
        for term in terms:
            tf = doc.get(term, 0)
            if tf:
                idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
                score += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * length / max(1, avg_len)))
        normalized = record["path"].rstrip("/") or "/"
        if any(path.rstrip("/") == normalized for path in re.findall(r"/[\w{}.-]+(?:/[\w{}.-]+)*", requirement)):
            score += 1000
        if score > 0:
            scored.append((score, index, record))
    ranked = [record for _, _, record in sorted(scored, key=lambda item: (-item[0], item[1]))]
    selected = ranked[:max(1, limit)]
    # Authentication and account-creation flows are common prerequisites for
    # API tests, but lexical ranking often misses "login" when requirements say
    # "log in". Add the highest-ranked matching operations explicitly.
    auth_terms = {"auth", "authenticated", "authenticate", "authentication", "login", "signin", "credential",
                  "password", "token", "user", "account", "permission", "owner", "private", "superuser"}
    prerequisites = []
    if auth_terms.intersection(terms):
        candidates = [row for row in records if re.search(
            r"login|sign.?in|auth|token|signup|register|users?/", row["path"] + " " + row.get("operationId", ""), re.I)]
        # Keep the sign-in and registration operations, which are common test
        # prerequisites and may have no lexical overlap with the requirement.
        prerequisites = [row for row in candidates if re.search(
            r"login|sign.?in|auth|token|signup|register", row["path"] + " " + row.get("operationId", ""), re.I)][:4]
        for row in prerequisites:
            if row not in selected:
                selected.append(row)
    scheme_map = spec.get("components", {}).get("securitySchemes", spec.get("securityDefinitions", {}))
    security_schemes = {}
    if isinstance(scheme_map, dict):
        for name, scheme in list(scheme_map.items())[:20]:
            if not isinstance(scheme, dict):
                continue
            summary = {key: scheme[key] for key in
                ("type", "scheme", "in", "name", "bearerFormat", "openIdConnectUrl") if key in scheme}
            flows = scheme.get("flows")
            if isinstance(flows, dict):
                summary["flows"] = {flow_name: {
                    key: flow[key] for key in ("tokenUrl", "authorizationUrl", "refreshUrl", "scopes") if key in flow
                } for flow_name, flow in flows.items() if isinstance(flow, dict)}
            security_schemes[name] = summary
    result = {"servers": servers, "securitySchemes": security_schemes, "operations": selected}
    while len(json.dumps(result, ensure_ascii=False)) > max_chars and selected:
        # Preserve auth prerequisites and remove lower-ranked ordinary context
        # first; otherwise the very endpoint that resolves authentication is
        # the first thing discarded when a spec is large.
        removable = next((i for i in range(len(selected) - 1, -1, -1)
                          if selected[i] not in prerequisites), len(selected) - 1)
        selected.pop(removable)
        result["operations"] = selected
    return result


def extract_openapi(requirement: str) -> tuple[dict | None, str | None]:
    """Read a trailing JSON or Python-literal OpenAPI object from a requirement."""
    if API_SPEC_MARKER not in requirement:
        return None, None
    source = requirement.split(API_SPEC_MARKER, 1)[1].strip()
    try:
        value = json.loads(source)
    except json.JSONDecodeError:
        try:
            value = ast.literal_eval(source)
        except (ValueError, SyntaxError):
            return None, source
    return (value if isinstance(value, dict) else None), source


def _servers(spec: dict) -> tuple[list[str], dict, dict]:
    paths = spec.get("paths", {})
    if isinstance(spec.get("servers"), list):
        bases = [str(row.get("url", "")) for row in spec["servers"] if isinstance(row, dict) and row.get("url")]
    else:
        schemes = spec.get("schemes") or ["https"]
        host = spec.get("host")
        base = spec.get("basePath", "")
        bases = [f"{scheme}://{host}{base}" for scheme in schemes if host]
    return bases, paths if isinstance(paths, dict) else {}, spec.get("definitions", spec.get("components", {}).get("schemas", {}))


def _writable_create_id(spec: dict, paths: dict, schemas: dict) -> bool:
    for route in paths.values():
        if not isinstance(route, dict) or not isinstance(route.get("post"), dict):
            continue
        operation = route["post"]
        parameters = operation.get("parameters", [])
        for parameter in parameters:
            if parameter.get("in") != "body":
                continue
            schema = parameter.get("schema", {})
            ref = schema.get("$ref", "")
            name = ref.rsplit("/", 1)[-1]
            if name in schemas and "id" in schemas[name].get("properties", {}):
                return True
        content = operation.get("requestBody", {}).get("content", {})
        for entry in content.values():
            schema = entry.get("schema", {})
            ref = schema.get("$ref", "")
            name = ref.rsplit("/", 1)[-1]
            if name in schemas and "id" in schemas[name].get("properties", {}):
                return True
            if "id" in schema.get("properties", {}):
                return True
    return False


def _uuid_length(node: ast.AST) -> int | None:
    """Return the known textual UUID length for a simple Python expression."""
    if isinstance(node, ast.Attribute) and node.attr == "hex" and isinstance(node.value, ast.Call):
        call = node.value
        if isinstance(call.func, ast.Attribute) and call.func.attr in {"uuid4", "randomUUID"}:
            return 32
    if isinstance(node, ast.Call):
        func = node.func
        if isinstance(func, ast.Attribute) and func.attr in {"uuid4", "randomUUID"}:
            return 36
        if isinstance(func, ast.Name) and func.id == "str" and len(node.args) == 1:
            return _uuid_length(node.args[0])
    return None


def _known_string_min_length(node: ast.AST, assignments: dict[str, ast.AST], depth: int = 0) -> int | None:
    """Infer only lengths provable from literals and UUID formatting; unknown pieces add zero."""
    if depth > 5:
        return None
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return len(node.value)
    if isinstance(node, ast.Name) and node.id in assignments:
        return _known_string_min_length(assignments[node.id], assignments, depth + 1)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left = _known_string_min_length(node.left, assignments, depth + 1)
        right = _known_string_min_length(node.right, assignments, depth + 1)
        return left + right if left is not None and right is not None else None
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        if isinstance(node.left, ast.Constant) and isinstance(node.left.value, str) \
                and isinstance(node.right, ast.Constant) and isinstance(node.right.value, int):
            return len(node.left.value) * max(0, node.right.value)
        if isinstance(node.right, ast.Constant) and isinstance(node.right.value, str) \
                and isinstance(node.left, ast.Constant) and isinstance(node.left.value, int):
            return len(node.right.value) * max(0, node.left.value)
    if isinstance(node, ast.JoinedStr):
        length = 0
        for part in node.values:
            if isinstance(part, ast.Constant) and isinstance(part.value, str):
                length += len(part.value)
            elif isinstance(part, ast.FormattedValue):
                uuid_length = _uuid_length(part.value)
                if uuid_length is not None:
                    length += uuid_length
                else:
                    # A non-UUID formatted expression has unknown length.
                    continue
        return length
    # A direct UUID expression may be used without an f-string.
    return _uuid_length(node)


def _body_property_schemas(spec: dict, operation: dict) -> dict[str, dict]:
    body_schemas = []
    request_body = operation.get("requestBody")
    if isinstance(request_body, dict):
        content = request_body.get("content", {})
        for entry in content.values() if isinstance(content, dict) else []:
            if isinstance(entry, dict) and isinstance(entry.get("schema"), dict):
                body_schemas.append(entry["schema"])
    for parameter in operation.get("parameters", []) if isinstance(operation.get("parameters"), list) else []:
        if isinstance(parameter, dict) and parameter.get("in") == "body" and isinstance(parameter.get("schema"), dict):
            body_schemas.append(parameter["schema"])
    properties = {}
    for schema in body_schemas:
        schema = _resolve_ref(spec, schema)
        for name, prop in schema.get("properties", {}).items() if isinstance(schema.get("properties"), dict) else []:
            resolved = _resolve_ref(spec, prop)
            if isinstance(resolved.get("maxLength"), int):
                properties[name] = resolved
    return properties


def _lint_python_request_string_lengths(spec: dict, source: str) -> list[str]:
    """Catch provable Python request-body string overflows without rejecting negative tests."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    assignments: dict[str, ast.AST] = {}
    response_assignments: dict[ast.AST, str] = {}
    expected_status: dict[str, int] = {}
    for parent in ast.walk(tree):
        if isinstance(parent, (ast.Assign, ast.AnnAssign)):
            value = parent.value
            targets = parent.targets if isinstance(parent, ast.Assign) else [parent.target]
            for target in targets:
                if isinstance(target, ast.Name) and value is not None:
                    assignments[target.id] = value
                    if isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute) \
                            and value.func.attr.lower() in {"get", "post", "put", "patch", "delete"}:
                        response_assignments[value] = target.id
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assert) or not isinstance(node.test, ast.Compare):
            continue
        comparison = node.test
        if len(comparison.ops) != 1 or not isinstance(comparison.ops[0], ast.Eq):
            continue
        for left, right in ((comparison.left, comparison.comparators[0]),
                            (comparison.comparators[0], comparison.left)):
            if (isinstance(left, ast.Attribute) and left.attr == "status_code"
                    and isinstance(left.value, ast.Name) and isinstance(right, ast.Constant)
                    and isinstance(right.value, int)):
                expected_status[left.value.id] = right.value

    def expression_text(node: ast.AST) -> str:
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        if isinstance(node, ast.Name) and node.id in assignments:
            return expression_text(assignments[node.id])
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return expression_text(node.left) + expression_text(node.right)
        if isinstance(node, ast.JoinedStr):
            return "".join(part.value for part in node.values
                           if isinstance(part, ast.Constant) and isinstance(part.value, str))
        return ""

    routes = spec.get("paths", {})
    issues = []
    for call, response_name in response_assignments.items():
        method = call.func.attr.lower()
        if not call.args:
            continue
        raw_url = expression_text(call.args[0])
        parsed = urlsplit(raw_url)
        route = parsed.path or raw_url.split("?", 1)[0]
        route = re.sub(r"\$\{[^}]+\}", "{parameter}", route)
        route = re.sub(r"\{[^/{}]+\}", "{parameter}", route)
        documented = None
        for path, operations in routes.items() if isinstance(routes, dict) else []:
            canonical = re.sub(r"\{[^/{}]+\}", "{parameter}", path)
            candidate = route.rstrip("/") or "/"
            if candidate == canonical.rstrip("/") and isinstance(operations, dict):
                documented = operations.get(method)
                break
        if not isinstance(documented, dict):
            continue
        body = next((kw.value for kw in call.keywords if kw.arg in {"json", "data"}), None)
        if not isinstance(body, ast.Dict):
            continue
        properties = _body_property_schemas(spec, documented)
        for key_node, value_node in zip(body.keys, body.values):
            if not isinstance(key_node, ast.Constant) or not isinstance(key_node.value, str):
                continue
            prop = properties.get(key_node.value)
            if not prop:
                continue
            observed_minimum = _known_string_min_length(value_node, assignments)
            limit = prop["maxLength"]
            if observed_minimum is None or observed_minimum <= limit:
                continue
            # Do not reject intentional boundary/negative cases whose own response is expected to be 4xx.
            if expected_status.get(response_name, 0) >= 400:
                continue
            issues.append(
                f"Generated request value for {method.upper()} {route} field {key_node.value!r} is provably "
                f"at least {observed_minimum} characters, exceeding OpenAPI maxLength {limit}."
            )
    return issues


def lint_generated_test(requirement: str, source: str, supplied_credentials: tuple[str, ...] = (),
                        expected_api_base_url: str | None = None) -> list[str]:
    """Report obvious contract mismatches; this is static triage, not proof of correctness."""
    spec, _ = extract_openapi(requirement)
    if not spec:
        return ["Could not parse an embedded OpenAPI object; contract conformance was not checked."]
    bases, paths, schemas = _servers(spec)
    issues: list[str] = []
    issues.extend(_lint_python_request_string_lengths(spec, source))

    if expected_api_base_url:
        expected = urlsplit(expected_api_base_url)
        declared_bases = [urlsplit(base) for base in bases]
        if declared_bases and all(expected.netloc.casefold() != base.netloc.casefold() for base in declared_bases):
            issues.append("Evaluation runner base URL conflicts with the server URL in OpenAPI.")
        literal_urls = re.findall(r"https?://[^'\"`\s)}]+", source, re.I)
        literal_hosts = {urlsplit(value.rstrip(".,;)")).netloc.casefold() for value in literal_urls}
        if expected.netloc.casefold() not in literal_hosts:
            issues.append(f"Generated source does not use the configured API host {expected.netloc!r}.")

    base_url_variables = {}
    for match in re.finditer(r"(?P<name>baseURL|baseUrl|BASE_URL)\s*[:=]\s*['\"`]([^'\"`]+)", source):
        base_url_variables[match.group("name")] = match.group(2)
        candidate = urlsplit(match.group(2))
        if candidate.netloc and bases and all(candidate.netloc.casefold() != urlsplit(base).netloc.casefold() for base in bases):
            issues.append(f"Generated base URL {candidate.scheme}://{candidate.netloc} differs from the OpenAPI server URL.")
        runner_uses_localhost = bool(expected_api_base_url and urlsplit(expected_api_base_url).hostname in {"localhost", "127.0.0.1"})
        if candidate.hostname and candidate.hostname in {"localhost", "127.0.0.1"} and not runner_uses_localhost:
            issues.append("Generated test targets localhost instead of the documented API server.")

    if not bases and not expected_api_base_url and re.search(r"\b(?:axios|fetch|request)\b", source):
        issues.append("OpenAPI does not declare a server URL; the test target cannot be verified without runner configuration.")

    if re.search(r"pytest\.mark\.parametrize", source) and not re.search(
            r"\b(each|every|all|multiple|several|range|boundary cases?)\b", requirement, re.I):
        issues.append("The requirement does not specify repeated scenarios; remove unnecessary pytest parametrization.")

    request_pattern = re.compile(
        r"(?:axios|api|request|requests|session|client)\.(?P<method>get|post|put|patch|delete)\s*\(\s*(?P<client_url>[`'\"][^`'\"]+[`'\"])"
        r"|fetch\s*\(\s*(?P<fetch_url>[`'\"][^`'\"]+)" , re.I)
    url_variables = {}
    assignment_pattern = re.compile(
        r"(?m)^\s*(?:(?:const|let|var)\s+)?(?P<name>[A-Za-z_$][\w$]*)\s*=\s*(?:[fFrRuUbB]{0,2})?"
        r"(?P<quote>['\"`])(?P<value>[^'\"`]+)(?P=quote)")
    for assignment in assignment_pattern.finditer(source):
        url_variables[assignment.group("name")] = assignment.group("value")
    request_calls = [(call.group("client_url") or call.group("fetch_url") or "", call.group("method"))
                     for call in request_pattern.finditer(source)]
    dynamic_request_pattern = re.compile(
        r"(?:axios|api|request|requests|session|client)\.(?P<method>get|post|put|patch|delete)\s*\(\s*(?P<name>[A-Za-z_$][\w$]*)\s*[,)]",
        re.I)
    request_calls.extend((url_variables[call.group("name")], call.group("method"))
                          for call in dynamic_request_pattern.finditer(source)
                          if call.group("name") in url_variables)
    used_operations = []
    for literal, method in request_calls:
        target = literal.strip("`'\"")
        base_reference = re.search(r"(?:\$\{|\{)?\b(BASE_URL|baseURL|baseUrl)\b\}?", target)
        route_target = target
        if base_reference and not re.match(r"https?://", target, re.I):
            route_target = target[:base_reference.start()] + target[base_reference.end():]
        parsed_target = urlsplit(route_target)
        route = parsed_target.path if parsed_target.scheme in {"http", "https"} else None
        if not route:
            route_match = re.search(r"(/[^`'\"?\s]*)", target)
            route = route_match.group(1) if route_match else None
        if not route:
            continue
        route = re.sub(r"\$\{[^}]+\}", "{parameter}", route.split("?", 1)[0])
        route = re.sub(r"\{[^/{}]+\}", "{parameter}", route)
        base_path = ""
        if parsed_target.scheme not in {"http", "https"} and base_reference:
            base_value = base_url_variables.get(base_reference.group(1), "")
            base_path = urlsplit(base_value).path
        effective_route = "/" + "/".join(part for part in (base_path.strip("/"), route.strip("/")) if part)
        if effective_route == "":
            effective_route = "/"
        known = False
        for documented, operations in paths.items():
            canonical = re.sub(r"\{[^/{}]+\}", "{parameter}", documented).rstrip("/") or "/"
            server_paths = ([urlsplit(base).path.rstrip("/") for base in bases]
                            or ([urlsplit(expected_api_base_url).path.rstrip("/")]
                                if expected_api_base_url else [""]))
            effective_documented = {
                "/" + "/".join(part for part in (server_path.strip("/"), canonical.strip("/")) if part)
                for server_path in server_paths
            }
            relative_route = route.rstrip("/") or "/"
            if (effective_route.rstrip("/") in {candidate.rstrip("/") for candidate in effective_documented}
                    or (not base_reference and parsed_target.scheme not in {"http", "https"}
                        and relative_route == canonical.rstrip("/"))):
                known = True
                if method and isinstance(operations, dict) and method.casefold() not in operations:
                    issues.append(f"Generated {method.upper()} request for {route!r} is not documented; available methods: "
                                  f"{', '.join(str(name).upper() for name in operations if name.casefold() in {'get','post','put','patch','delete','head','options'})}.")
                elif method and isinstance(operations, dict):
                    operation = operations.get(method.casefold())
                    if isinstance(operation, dict):
                        used_operations.append((documented, method.casefold(), operation))
                break
        if not known:
            fallback_paths = ([urlsplit(base).path.rstrip("/") for base in bases]
                              or ([urlsplit(expected_api_base_url).path.rstrip("/")]
                                  if expected_api_base_url else []))
            missing_prefix = next((server_path for server_path in fallback_paths
                                   if base_reference and server_path.strip("/")
                                   and effective_route.rstrip("/") == route.rstrip("/")), None)
            if missing_prefix:
                issues.append(f"Generated effective request path {effective_route!r} is missing the OpenAPI server prefix {missing_prefix!r}.")
            else:
                issues.append(f"Generated request path {effective_route!r} is not listed in the OpenAPI paths.")

    auth_cue = re.search(
        r"\b(?:superuser|administrator|admin|authenticated|authenticate|authentication|access\s+token|bearer\s+token|authorization|logged\s+in)\b",
        requirement, re.I)
    source_uses_auth = re.search(r"authorization|bearer|access_token|auth(?:entication)?[_ -]?token", source, re.I)
    if auth_cue and source_uses_auth:
        for used_path, used_method, used_operation in used_operations:
            if used_operation.get("security") or used_operation.get("authenticationRequired"):
                continue
            used_segments = {token for token in tokenize(used_path)
                             if token not in {"api", "private", "public"} and not re.fullmatch(r"v\d+", token)}
            used_summary = set(tokenize(" ".join(str(used_operation.get(field, ""))
                                                    for field in ("summary", "operationId"))))
            alternatives = []
            for candidate_path, candidate_methods in paths.items():
                candidate = candidate_methods.get(used_method) if isinstance(candidate_methods, dict) else None
                if not isinstance(candidate, dict) or not (candidate.get("security") or candidate.get("authenticationRequired")):
                    continue
                if re.search(r"login|sign.?in|token|auth", candidate_path, re.I):
                    continue
                candidate_segments = {token for token in tokenize(candidate_path)
                                      if token not in {"api", "private", "public"} and not re.fullmatch(r"v\d+", token)}
                candidate_summary = set(tokenize(" ".join(str(candidate.get(field, ""))
                                                            for field in ("summary", "operationId"))))
                same_resource = bool(used_segments & candidate_segments) and (
                    used_segments <= candidate_segments or candidate_segments <= used_segments
                    or len(used_segments & candidate_segments) / max(1, len(used_segments | candidate_segments)) >= 0.5)
                same_action = bool(used_summary & candidate_summary)
                if same_resource and same_action:
                    alternatives.append(candidate_path)
            if alternatives:
                issues.append(
                    "The requirement names an authenticated or privileged actor, but this request uses an "
                    "unprotected operation while a similarly named authenticated operation is documented; "
                    f"check the protected path(s): {', '.join(sorted(set(alternatives)))}.")
                break

    for used_path, used_method, operation in used_operations:
        if used_method not in {"put", "patch"}:
            continue
        path_id = any(isinstance(param, dict) and param.get("in") == "path"
                      and str(param.get("name", "")).casefold() == "id"
                      for param in operation.get("parameters", []))
        body = operation.get("requestBody", {})
        body_has_id = False
        for media in body.get("content", {}).values() if isinstance(body, dict) else []:
            schema = media.get("schema", {}) if isinstance(media, dict) else {}
            if isinstance(schema, dict) and "id" in schema.get("properties", {}):
                body_has_id = True
        error_descriptions = " ".join(str(row.get("description", ""))
                                       for status, row in operation.get("responses", {}).items()
                                       if str(status).startswith("4") and isinstance(row, dict))
        documents_id_mismatch = bool(re.search(r"(?:id.{0,40}mismatch|mismatch.{0,40}id)",
                                               error_descriptions, re.I))
        has_body_id = bool(re.search(r"[\"']id[\"']\s*:", source, re.I))
        if path_id and body_has_id and documents_id_mismatch and not has_body_id:
            issues.append(
                f"OpenAPI {used_method.upper()} {used_path} documents both a path id and an ID-mismatch error, "
                "but the generated request source has no id field in its JSON body; include the same id as the path parameter."
            )
            break

    bounded_request = re.search(r"\b(?:timeout\s*[:=]|AbortSignal\.timeout\s*\()", source)
    controller_timeout = ("new AbortController" in source and "setTimeout" in source
                          and re.search(r"\.abort\s*\(\)", source))
    if bounded_request is None and not controller_timeout:
        issues.append("Generated HTTP requests do not include an evident bounded timeout.")
    for variable in re.findall(r"process\.env\.([A-Z][A-Z0-9_]*)", source):
        if variable not in supplied_credentials and re.search(rf"process\.env\.{re.escape(variable)}\s*(?:\?\?|\|\|)?\s*['\"](?:YOUR_|PLACEHOLDER|CHANGEME)", source, re.I):
            issues.append(f"Generated source contains a placeholder credential via {variable}.")
        elif variable not in supplied_credentials and re.search(r"(?:TOKEN|KEY|SECRET|PASSWORD)", variable, re.I):
            issues.append(f"Generated source depends on credential variable {variable!r}, but no credential was supplied.")

    if "unique" in requirement.casefold() and _writable_create_id(spec, paths, schemas):
        if re.search(r"\bid\s*:", source) is None:
            issues.append("Requirement asks for a unique created resource, and OpenAPI exposes a writable id field, but the request code does not assign an id.")
    return list(dict.fromkeys(issues))
