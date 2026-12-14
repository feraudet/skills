# The 43 signs of an AI-made website

List rewritten from the idea of the Codelynx sheet https://codelynx.dev/ressources/liste. Each sign is a default setting that an agent picks when nobody gives it direction. Column "Detection": `scan` = the scanner finds it, `eye` = judged on the rendered page.

## Colors and surfaces

| No. | Sign | Detection | Instead |
|---|---|---|---|
| 01 | Purple gradient on a black background | scan: `from-purple`, `via-violet`, `#7c3aed`, `#8b5cf6` | A brand color, flat or as a gradient of two close shades |
| 02 | Pure white background everywhere | eye | A tinted white or a real surface color, and at least one section that changes the rhythm |
| 03 | Neon colors on a dark background | scan: `cyan-400`, `lime-400`, `fuchsia-500`, `#00ffff` | Contrast through value, not through glow |
| 04 | Glowing borders in dark mode | scan: `shadow-[0_0_`, colored `box-shadow: 0 0 20px` | 1 px border, neutral, a little lighter than the surface |
| 05 | Tailwind indigo buttons | scan: `bg-indigo-500`, `bg-indigo-600`, `#6366f1`, `#4f46e5` | The brand color, contrast checked |
| 06 | Grain on a gradient | scan: `noise`, `grain`, `feTurbulence` | Remove the gradient, or a real photo |
| 07 | Colored border on every card | scan: `border-*-500` on the cards | Neutral borders, color only for the one card that matters |

## Layout

| No. | Sign | Detection | Instead |
|---|---|---|---|
| 08 | Big centered title with two buttons below | eye | Left-aligned title, product visible, a single main action |
| 09 | Three feature cards side by side | eye: `grid-cols-3` icon + title + 2 lines | Show the feature at work: screenshot, demo, one per section |
| 10 | Bento grid | scan: `col-span-2`, `row-span-2` | Only if the contents really have different sizes |
| 11 | Very rounded corners everywhere | scan: repeated `rounded-2xl`, `rounded-3xl` | A radius scale (6 px controls, 12 px cards) |
| 12 | Shadow under every card | scan: repeated `shadow-lg`, `shadow-xl` | Shadow only for what floats (menu, dialog) |
| 13 | Frosted glass | scan: `backdrop-blur`, `bg-white/10`, `backdrop-filter` | Solid surfaces; blur at most for a sticky header |
| 14 | Dot grid in the background | scan: `radial-gradient(` as a pattern, `bg-dot`, `grid-pattern` | Nothing, or a texture specific to the brand |
| 15 | Big blurry blobs behind the title | scan: `blur-3xl`, `blur-[100px]` | Nothing: the product image carries the top of the page |
| 16 | Different spacing between each section | eye: `py-16`, `py-20`, `py-24`, `py-32` mixed | One spacing scale, the same everywhere |

## Icons

| No. | Sign | Detection | Instead |
|---|---|---|---|
| 17 | Sparkling stars to say "AI" | scan: `Sparkles`, `✨` | Say what the AI does, or show it |
| 18 | One Lucide icon per card | scan: `lucide-react` | Fewer icons, real visuals |
| 19 | Emoji in headings | scan: emoji in `h1` to `h3` | No emoji in a heading |
| 20 | Small green check mark in front of every line | scan: `Check`, `CheckCircle` + `text-green-*` | Plain list; check marks only in a comparison table |

## Typography

| No. | Sign | Detection | Instead |
|---|---|---|---|
| 21 | Inter, Geist or Space Grotesk by default | scan: font imports, `font-family` | A font chosen for the brand (Inter is allowed if it is the site's style guide) |
| 22 | Italic serif word in the middle of the title | scan: `Instrument Serif`, `font-serif italic` in a title | A single title style; emphasis through weight or color |
| 23 | Gradient on the title | scan: `bg-clip-text text-transparent` | Solid color text |

## Animation

| No. | Sign | Detection | Instead |
|---|---|---|---|
| 24 | Counter that climbs to "10,000+" | scan: counting libs, `10,000+`, `10k+` | The real figure, static, with its source; no figure if there is none |
| 25 | Hover animation everywhere | scan: repeated `hover:scale`, `hover:-translate-y`, `transition-all` | Hover feedback only on what is clickable, subtle |
| 26 | Fade-in on every scroll | scan: `whileInView`, `data-aos`, `aos` | Content visible on load |
| 27 | Animations too slow | scan: `duration-700` and more | 150 to 250 ms, never blocking reading |

## Text and content

| No. | Sign | Detection | Instead |
|---|---|---|---|
| 28 | "It's not X, it's Y" | scan: `not just`, `ce n'est pas`, `non seulement` | Say what it is, directly |
| 29 | AI words: booster, révolutionner, propulser, sans effort, seamless | scan | Concrete verb and real result |
| 30 | Em-dashes | scan: em-dash (U+2014) or en-dash (U+2013) in the text | Comma, colon, two sentences |
| 31 | "New" badge above the title | scan: `New`, `Nouveau` near the `h1` | Only for a real launch, dated |
| 32 | Fake testimonials, generic avatar | scan: `pravatar`, `randomuser`, `John Doe` | Real quotes (name, role, link) or no section |
| 33 | Three plans with "Most popular" in the middle | scan: `Most popular`, `Le plus populaire` | The real offer; a single plan is enough |
| 34 | No real demo of the product | eye: nothing on the first screen | Show the product at work, first screen |
| 35 | Unstyled shadcn charts | scan: default `ChartContainer` | Brand colors, real data, titled axes |
| 36 | Sun and moon button nobody asked for | scan: `ThemeToggle` | Follow the system theme, or a single polished theme |

## What is missing (the strongest signs)

| No. | Sign | Detection | Instead |
|---|---|---|---|
| 37 | No legal notice | scan: no route or link `mentions`, `legal` | A real page with the company's information (`TODO` fields for what is missing, nothing invented) |
| 38 | No privacy policy | scan: no route or link `confidentialite`, `privacy` | A real page, linked in the footer and in every form |
| 39 | "Create Next App" or "Vite + React" tab | scan | A real `<title>` per page: site name + page subject |
| 40 | Default favicon | scan: `vite.svg`, `next.svg`, `vercel.svg` | The site's favicon and an `apple-touch-icon` |
| 41 | No Open Graph image | scan: no `og:image` | One 1200×630 image per page, with its title |
| 42 | Footer full of dead links | scan: `href="#"`, `href=""` | Only links that lead somewhere |
| 43 | Slow pages | eye: Lighthouse, Network tab | Optimized images, server rendering, no 3 MB video at the top of the page |
