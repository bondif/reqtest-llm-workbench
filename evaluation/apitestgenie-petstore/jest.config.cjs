module.exports = {
  rootDir: '/opt/runner',
  roots: ['<rootDir>/input'],
  testEnvironment: 'node',
  testMatch: ['<rootDir>/input/**/*.test.ts'],
  testTimeout: 20000,
  transform: {
    '^.+\\.tsx?$': ['ts-jest', {
      diagnostics: false,
      tsconfig: { module: 'CommonJS', esModuleInterop: true, target: 'ES2020' }
    }]
  }
};
