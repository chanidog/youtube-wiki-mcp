import { defineConfig } from "vite-plus";

export default defineConfig({
  pack: {
    deps: {
      // tsdown <0.23 compatibility: resolve external dependency subpaths.
      resolveDepSubpath: true,
    },
    entry: ["src/index.ts"],
    format: ["esm"],
    fixedExtension: false,
    target: "node18",
    clean: true,
    sourcemap: true,
    banner: { js: "#!/usr/bin/env node" },
    dts: false,
  },
  fmt: {
    ignorePatterns: ["openspec/**", ".opencode/**"],
  },
  lint: {
    ignorePatterns: ["openspec/**", ".opencode/**"],
    jsPlugins: [{ name: "vite-plus", specifier: "vite-plus/oxlint-plugin" }],
    rules: { "vite-plus/prefer-vite-plus-imports": "error" },
    options: { typeAware: true, typeCheck: true },
  },
});
