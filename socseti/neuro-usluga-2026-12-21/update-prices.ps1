$ErrorActionPreference='Stop'
$root='C:/Users/user/Claude/Новый проект задание'
$pack=Join-Path $root 'socseti/neuro-usluga-2026-12-21'
$r=gh api 'repos/maryza2603/moy-proekt/contents/portfolio/index.html?ref=gh-pages' | ConvertFrom-Json
if($LASTEXITCODE){throw 'Fetch failed'}
$s=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($r.content))
[IO.File]::WriteAllText((Join-Path $pack 'backup/live-portfolio-before.html'),$s)
$s=$s.Replace('от 500 ₽','от 1 000 ₽').Replace('1 кадр - 500 ₽','1 кадр - 1 000 ₽').Replace('5 кадров - 1 500 ₽','5 кадров - 3 000 ₽').Replace('10 кадров - 2 500 ₽','10 кадров - 5 000 ₽').Replace('<p class="neuro-sum">500 ₽</p>','<p class="neuro-sum">1 000 ₽</p>').Replace('<p class="neuro-sum">1 500 ₽</p>','<p class="neuro-sum">3 000 ₽</p>').Replace('<p class="neuro-sum">2 500 ₽</p>','<p class="neuro-sum">5 000 ₽</p>')
$body=@{message='Update neuro photosession prices to Kwork rates';branch='gh-pages';sha=$r.sha;content=[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($s))}|ConvertTo-Json
$body | Set-Content (Join-Path $pack 'publish-request.json') -Encoding utf8
 gh api --method PUT repos/maryza2603/moy-proekt/contents/portfolio/index.html --input (Join-Path $pack 'publish-request.json') --jq '.commit.html_url'
if($LASTEXITCODE){throw 'Publish failed'}
