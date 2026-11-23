FROM node:22-alpine@sha256:0a7108bf6c7bf5de370ffb1a3ed6be93d405b43ff159f681a8d18c0e2bc2e402
WORKDIR /opt/runner
RUN mkdir -p input \
 && npm init -y >/dev/null \
 && npm install --no-audit --no-fund --save-exact \
    jest@29.7.0 ts-jest@29.3.4 typescript@5.8.3 @types/jest@29.5.14 \
    axios@1.9.0 supertest@7.1.3 @types/supertest@6.0.3 node-fetch@2.7.0
COPY jest.config.cjs /opt/runner/jest.config.cjs
CMD ["node", "/opt/runner/node_modules/jest/bin/jest.js", "--runInBand", "--forceExit", "--config", "/opt/runner/jest.config.cjs"]
