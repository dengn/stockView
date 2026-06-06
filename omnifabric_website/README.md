# OmniFabric Website

Marketing/landing site for **OmniFabric**.

> **Note:** This project is currently developed inside the `stockView` repository
> (branch `claude/omnifabric-website-setup-EHDES`) because the session could not
> create a standalone `omnifabric_website` GitHub repo. The directory is
> self-contained — once the standalone repo exists, copy `omnifabric_website/`
> into it and it will work as-is.

## Tech

Zero-build static site: plain HTML, CSS, and vanilla JavaScript. No dependencies,
no toolchain required.

## Structure

```
omnifabric_website/
├── index.html            # Landing page
├── assets/
│   ├── css/style.css     # Styles
│   ├── js/main.js        # Front-end behaviour
│   └── img/              # Images
└── README.md
```

## Develop locally

Just open `index.html` in a browser, or serve the folder with any static server:

```bash
# Python
python3 -m http.server 8080
# then visit http://localhost:8080
```

## Migrating to a standalone repo

```bash
# from the new, empty omnifabric_website repo
cp -r /path/to/stockView/omnifabric_website/* .
git add .
git commit -m "Initial OmniFabric website"
git push
```
