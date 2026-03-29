@echo off
setlocal
node "%~dp0..\node_modules\.pnpm\esbuild@0.21.5\node_modules\esbuild\bin\esbuild" %*
