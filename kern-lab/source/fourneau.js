// L'ouvrier : un Python, avec dedans la version pure de Kern-Lab et le pont (cuisine.py).
// Il reçoit les deux paquets, puis une demande à la fois. Rien ne sort : le moindre
// fichier que réclame Python est servi depuis les paquets, et l'adresse est fausse exprès.
const ICI = "https://kern-lab.invalid/";
const TYPES = { wasm: "application/wasm", mjs: "text/javascript", json: "application/json" };
let py, pont;

async function deballe(paquet) {
  const flux = paquet.stream().pipeThrough(new DecompressionStream("gzip"));
  const octets = new Uint8Array(await new Response(flux).arrayBuffer());
  const long = new DataView(octets.buffer).getUint32(0, true), fichiers = new Map();
  let place = 4 + long;
  for (const [nom, taille] of JSON.parse(new TextDecoder().decode(octets.subarray(4, place)))) {
    fichiers.set(nom, octets.subarray(place, place += taille));
  }
  return fichiers;
}

async function allume({ moteur, outil }) {
  const [machine, recettes] = await Promise.all([deballe(moteur), deballe(outil)]);
  self.fetch = async (demande) => {
    const nom = String(demande?.url ?? demande).split("/").pop().split("?")[0], octets = machine.get(nom);
    if (!octets) throw new TypeError(`Kern-Lab ne va rien chercher au-dehors (${nom})`);
    return new Response(octets, { headers: { "content-type": TYPES[nom.split(".").pop()] || "application/octet-stream" } });
  };
  const module = async (nom) => {
    const adresse = URL.createObjectURL(new Blob([machine.get(nom)], { type: "text/javascript" }));
    try { return await import(adresse); } finally { URL.revokeObjectURL(adresse); }
  };
  const [{ loadPyodide }, asm] = await Promise.all([module("pyodide.mjs"), module("pyodide.asm.mjs")]);
  py = await loadPyodide({ indexURL: ICI, packageBaseUrl: ICI, createPyodideModule: asm.default, stdout() {}, stderr() {} });
  await py.loadPackage(["numpy", "shapely", "fonttools", "uharfbuzz"], { messageCallback() {} });
  for (const [nom, octets] of recettes) {
    const chemin = "/cuisine/" + nom;
    py.FS.mkdirTree(chemin.slice(0, chemin.lastIndexOf("/")));
    py.FS.writeFile(chemin, octets);
  }
  machine.clear();
  pont = py.runPython(`
import sys, json
sys.path[:0] = ["/cuisine", "/cuisine/outils/kern-lab", "/cuisine/outils"]
import cuisine
def sers(fonction, arguments):
    """Une demande de la page. Les octets arrivent et repartent tels quels, le reste en JSON."""
    a = [x.to_bytes() if hasattr(x, "to_bytes") else json.loads(x) for x in arguments]
    r = getattr(cuisine, fonction)(*a)
    octets, reste = r if isinstance(r, tuple) else (None, r)
    return octets, json.dumps(reste)
sers`);
}

onmessage = async ({ data }) => {
  const { id, allumer, fonction, arguments: a } = data;
  try {
    if (allumer) { await allume(allumer); return postMessage({ id, memoire: py._module.HEAPU8.length }); }
    const r = pont(fonction, a), [octets, texte] = [r.get(0), r.get(1)];
    let sortie = null;
    if (octets !== undefined && octets !== null) { sortie = octets.toJs(); octets.destroy(); }
    r.destroy();
    postMessage({ id, octets: sortie, reste: JSON.parse(texte), memoire: py._module.HEAPU8.length }, sortie ? [sortie.buffer] : []);
  } catch (e) {
    postMessage({ id, erreur: String(e?.message || e).trim().split("\n").slice(-3).join(" ").slice(0, 400), mort: !!e?.pyodide_fatal_error || e instanceof RangeError || e instanceof WebAssembly.RuntimeError });
  }
};
postMessage({ debout: true });
