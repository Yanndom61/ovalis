/**
 * Construit dist-test/ovalis-test.html : un seul fichier, hors ligne.
 * JS regroupé, police et images incluses. Aucun service worker.
 */
import { readFileSync, writeFileSync, mkdirSync, readdirSync, statSync } from "node:fs";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";
import esbuild from "esbuild";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");

function walk(dir, out = []) {
  for (const name of readdirSync(dir)) {
    const abs = join(dir, name);
    if (statSync(abs).isDirectory()) walk(abs, out);
    else if (name.endsWith(".png")) out.push(abs);
  }
  return out;
}

function dataUri(file, mime) {
  const b64 = readFileSync(file).toString("base64");
  return `data:${mime};base64,${b64}`;
}

const embedded = {};
for (const file of walk(join(root, "assets"))) {
  const key = "./" + relative(root, file).split("\\").join("/");
  embedded[key] = dataUri(file, "image/png");
}

const css = readFileSync(join(root, "css/style.css"), "utf8")
  .replace(/url\("\.\.\/fonts\/(AtkinsonHyperlegible-[^"]+\.woff2)"\)/g, (_, name) => {
    return `url("${dataUri(join(root, "fonts", name), "font/woff2")}")`;
  });

const js = await esbuild.build({
  absWorkingDir: root,
  entryPoints: ["js/main.js"],
  bundle: true,
  format: "iife",
  target: "es2022",
  write: false,
  legalComments: "none",
});

const html = `<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">
  <meta name="theme-color" content="#14324C">
  <title>Ovalis — essai</title>
  <style>
${css}
  </style>
</head>
<body>
  <div id="rotate" role="status">
    <div class="phone" aria-hidden="true"></div>
    <h1>Tourne ton téléphone</h1>
    <p>Ovalis se joue à l'horizontale, comme une console.</p>
  </div>
  <div id="app" data-text="grand" data-cb="1" data-mode="title">
    <canvas id="view"></canvas>
    <div id="fade"></div>
    <div id="ui"></div>
    <div id="toast" hidden></div>
    <div id="controls" hidden>
      <div id="stick-zone" aria-hidden="true"></div>
      <div id="stick" hidden><div></div></div>
      <button type="button" id="btn-b" aria-label="Bouton B : menu ou retour">B</button>
      <button type="button" id="btn-a" aria-label="Bouton A : confirmer">A</button>
    </div>
  </div>
  <script>
    window.OVALIS_TEST = true;
    window.OVALIS_EMBEDDED = ${JSON.stringify(embedded)};
  </script>
  <script>
${js.outputFiles[0].text}
  </script>
</body>
</html>
`;

mkdirSync(join(root, "dist-test"), { recursive: true });
const out = join(root, "dist-test/ovalis-test.html");
writeFileSync(out, html);
console.log("écrit", out, Math.round(html.length / 1024), "Ko");
