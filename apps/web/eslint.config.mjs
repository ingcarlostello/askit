import { defineConfig, globalIgnores } from "eslint/config";
import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";

const eslintConfig = defineConfig([
  ...nextVitals,
  ...nextTs,
  // Override default ignores of eslint-config-next.
  globalIgnores([
    // Default ignores of eslint-config-next:
    ".next/**",
    "out/**",
    "build/**",
    "next-env.d.ts",
    // Generated from the API's OpenAPI by `npm run gen:api-types`.
    "src/lib/api/schema.d.ts",
    // The widget's loader, built by `npm run build:widget`.
    "public/widget.js",
  ]),
]);

export default eslintConfig;
