# 使用 XeLaTeX 编译需求分析 PDF
$ErrorActionPreference = "Stop"
$Docs = (Join-Path $PSScriptRoot "..\docs") | Resolve-Path
Set-Location $Docs

Write-Host "Compiling requirement_analysis.tex with xelatex..." -ForegroundColor Cyan
xelatex -interaction=nonstopmode requirement_analysis.tex
xelatex -interaction=nonstopmode requirement_analysis.tex

$src = Join-Path $Docs "requirement_analysis.pdf"
$out = Join-Path $Docs "数据库需求分析提交-赵昶斌-PB23111575.pdf"
if (-not (Test-Path $src)) { throw "LaTeX build failed: requirement_analysis.pdf not found" }
Copy-Item -Force $src $out
Write-Host "PDF generated: $out" -ForegroundColor Green
