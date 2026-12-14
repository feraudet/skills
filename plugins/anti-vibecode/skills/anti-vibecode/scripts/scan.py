#!/usr/bin/env python3
"""Scanner anti-vibecode : cherche dans un projet web les signes détectables par motif.

Usage : python3 scan.py <racine du projet>
Lit seulement (aucune écriture). Affiche, par signe : fichier:ligne et extrait, puis les signes
« à l'œil » et le compte final. Code de sortie 0 dans tous les cas.
"""
import re
import sys
from pathlib import Path

EXTS = {".astro", ".tsx", ".jsx", ".ts", ".js", ".mjs", ".vue", ".svelte", ".html", ".css", ".scss", ".md", ".mdx"}
IGNORE = {"node_modules", "dist", "build", ".next", ".astro", ".git", ".vercel", "coverage", ".turbo", "public/pagefind"}
TEXTE = {".md", ".mdx", ".astro", ".html", ".tsx", ".jsx", ".vue", ".svelte"}
# Docs internes du repo, jamais affichées sur le site (sinon faux positifs 11, 24, 30).
DOCS_INTERNES = {"CLAUDE.md", "AGENTS.md", "README.md", "SPECS.md", "ROADMAP.md", "CHANGELOG.md"}

# (numéro, nom, regex, seuil) : le signe compte s'il y a au moins `seuil` occurrences dans le projet.
MOTIFS = [
    ("01", "Dégradé violet", r"\b(?:from|via|to)-(?:purple|violet)-\d|#(?:7c3aed|8b5cf6|a855f7)\b", 1),
    ("03", "Couleurs néon", r"\b(?:text|bg|from|to|via)-(?:cyan|lime)-400\b|\bfuchsia-500\b|#00ffff\b|#0ff\b", 1),
    ("04", "Bordures lumineuses", r"shadow-\[0_0_|box-shadow:\s*0\s+0\s+\d{2,}px", 1),
    ("05", "Boutons indigo Tailwind", r"\bbg-indigo-(?:500|600)\b|#(?:6366f1|4f46e5)\b", 1),
    ("06", "Grain sur dégradé", r"feTurbulence|\b(?:noise|grain)(?:-overlay|\.png|\.svg)\b", 1),
    ("10", "Grille bento", r"\b(?:col|row)-span-2\b", 3),
    ("11", "Coins très arrondis partout", r"\brounded-(?:2xl|3xl)\b", 6),
    ("12", "Ombre sous chaque carte", r"\bshadow-(?:lg|xl|2xl)\b", 6),
    ("13", "Verre dépoli", r"backdrop-blur|backdrop-filter", 1),  # bg-white/10 seul = bouton translucide, pas du verre
    ("14", "Grille de points en fond", r"\bbg-dot|grid-pattern|radial-gradient\([^)]*1px", 1),
    ("15", "Taches floues", r"\bblur-(?:3xl|\[\d{3}px\])", 1),
    ("17", "Étoiles « IA »", r"\bSparkles\b|✨", 1),
    ("18", "Icônes Lucide", r"from ['\"]lucide-(?:react|astro|vue|svelte)['\"]", 4),
    ("19", "Emoji dans un titre", r"<h[1-3][^>]*>[^<]*[\U0001F300-\U0001FAFF☀-➿]|^#{1,3} .*[\U0001F300-\U0001FAFF]", 1),
    ("20", "Coches vertes partout", r"\b(?:CheckCircle2?|Check)\b[^\n]{0,80}text-green-\d", 3),
    ("21", "Police par défaut (Inter, Geist, Space Grotesk)", r"family=(?:Inter|Geist|Space\+Grotesk)|@fontsource(?:-variable)?/(?:inter|geist|space-grotesk)|font-family:[^;]*\b(?:Inter|Geist|Space Grotesk)\b|geist/font", 1),
    ("22", "Serif italique dans le titre", r"Instrument[ +]Serif|font-serif italic", 1),
    ("23", "Dégradé sur le titre", r"bg-clip-text[^\"']*text-transparent|text-transparent[^\"']*bg-clip-text", 1),
    ("24", "Compteurs gonflés", r"\b\d{1,3}[,  ]?\d{3}\+|\b\d+k\+|react-countup|countup\.js", 1),
    ("25", "Survol animé partout", r"hover:scale-|hover:-translate-y|transition-all", 6),
    ("26", "Fondu à chaque scroll", r"whileInView|data-aos|\baos\.(?:js|css)\b", 1),
    ("27", "Animations lentes", r"\bduration-(?:700|1000)\b|duration:\s*(?:[1-9]\d*(?:\.\d+)?)\s*[,}]", 1),
    ("28", "« Ce n'est pas X, c'est Y »", r"\bnot just\b|\bce n'est pas (?:juste|seulement|simplement)\b|\bnon seulement\b", 1),
    ("29", "Mots d'IA", r"\b(?:boost(?:er|ez)?|révolutionn\w*|propuls(?!é par)\w*|sans effort|seamless(?:ly)?|effortless(?:ly)?|unleash|supercharge)\b", 1),  # « Propulsé par X » = mention d'attribution
    ("30", "Tirets cadratins", r"[\u2013\u2014]", 1),
    ("31", "Badge « Nouveau »", r">\s*(?:New|Nouveau)\s*<", 1),
    ("32", "Faux témoignages", r"pravatar|randomuser\.me|\bJohn Doe\b|\bJane Doe\b", 1),
    ("33", "« Le plus populaire »", r"Most popular|Le plus populaire|\bPopular\b", 1),
    ("35", "Graphiques shadcn par défaut", r"\bChartContainer\b", 1),
    ("36", "Bouton soleil et lune", r"\bThemeToggle\b|\bModeToggle\b", 1),
    ("39", "Titre par défaut", r"Create Next App|Vite \+ React|<title>React App", 1),
    ("40", "Favicon par défaut", r"(?:vite|next|vercel)\.svg", 1),
    ("42", "Liens morts", r"href=([\"'])#?\1", 1),  # même quote des deux côtés (sinon `href="' + url` en JS)
]
# Signes « manquants » : détectés par absence dans tout le projet.
MANQUANTS = [
    ("37", "Pas de mentions légales", r"mentions[-_ ]l[ée]gales|/legal\b|imprint"),
    ("38", "Pas de politique de confidentialité", r"confidentialit|privacy"),
    ("41", "Pas d'image Open Graph", r"og:image|opengraph-image|ogImage|og-image"),
]
A_L_OEIL = ["02 Fond blanc pur partout", "08 Titre centré avec deux boutons", "09 Trois cartes côte à côte",
            "16 Espacement irrégulier entre sections", "34 Aucune démo du produit au premier écran", "43 Pages lentes"]


def fichiers(racine):
    for p in racine.rglob("*"):
        if p.is_file() and p.suffix in EXTS and p.name not in DOCS_INTERNES:
            rel = p.relative_to(racine).as_posix()
            if not any(part in IGNORE for part in p.relative_to(racine).parts) and "public/pagefind" not in rel:
                yield p, rel


def main():
    racine = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    trouves = {n: [] for n, *_ in MOTIFS}
    tout = []
    for p, rel in fichiers(racine):
        try:
            texte = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        tout.append(texte)
        for num_l, ligne in enumerate(texte.splitlines(), 1):
            for n, _nom, rx, _s in MOTIFS:
                if n in ("28", "29", "30") and p.suffix not in TEXTE:
                    continue
                # Un commentaire de code n'est pas affiché (sinon faux positif 30).
                if n in ("28", "29", "30") and re.match(r"\s*(?://|/\*|\*|\{/\*|<!--|#)", ligne):
                    continue
                if re.search(rx, ligne, re.I if n in ("28", "29") else 0):
                    trouves[n].append(f"{rel}:{num_l}  {ligne.strip()[:110]}")
    corpus = "\n".join(tout)
    nb_signes = 0
    print(f"anti-vibecode : {racine}\n")
    for n, nom, _rx, seuil in MOTIFS:
        occ = trouves[n]
        if len(occ) >= seuil:
            nb_signes += 1
            print(f"✗ {n}  {nom}  ({len(occ)} occurrence(s))")
            for o in occ[:5]:
                print(f"      {o}")
            if len(occ) > 5:
                print(f"      ... et {len(occ) - 5} autres")
    for n, nom, rx in MANQUANTS:
        if not re.search(rx, corpus, re.I):
            nb_signes += 1
            print(f"✗ {n}  {nom}")
    print("\nÀ vérifier à l'œil sur la page rendue :")
    for s in A_L_OEIL:
        print(f"  ? {s}")
    print(f"\n{nb_signes} signe(s) trouvé(s) par le scanner sur {len(MOTIFS) + len(MANQUANTS)} détectables (43 signes en tout).")


if __name__ == "__main__":
    main()
