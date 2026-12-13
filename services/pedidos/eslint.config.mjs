import js from '@eslint/js';
import prettier from 'eslint-config-prettier';
import globals from 'globals';

export default [
  { ignores: ['coverage/'] },
  js.configs.recommended,
  prettier,
  { files: ['src/**/*.js'], languageOptions: { globals: globals.node } },
  { files: ['test/**/*.js'], languageOptions: { globals: { ...globals.node, ...globals.jest } } },
];
