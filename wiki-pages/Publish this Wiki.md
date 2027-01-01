# Publish this Wiki

These Markdown files are prepared for the GitHub Wiki of
`JawharSoussia/studyos`. GitHub stores Wiki pages in a separate Git repository;
they are not published by pushing to the main project repository.

## 1. Enable and initialize the Wiki

1. Open the StudyOS repository on GitHub.
2. Go to **Settings**, then **General**.
3. Under **Features**, enable **Wikis**.
4. Open the repository's **Wiki** tab and create the first page.

The initial page creation initializes the Wiki repository.

## 2. Clone the Wiki repository

From the StudyOS project root in PowerShell:

```powershell
git clone https://github.com/JawharSoussia/studyos.wiki.git ..\studyos-wiki
```

If GitHub gives you a different clone URL in the Wiki interface, use that URL.

## 3. Copy these prepared pages

Still from the StudyOS project root:

```powershell
Copy-Item .\wiki-pages\*.md ..\studyos-wiki\
```

The file `_Sidebar.md` controls Wiki navigation. Keep it at the root of the
Wiki clone.

## 4. Commit and push the Wiki

```powershell
Set-Location ..\studyos-wiki
git add .
git commit -m "Add StudyOS project wiki"
git push
```

Refresh the Wiki tab to check the Home page and sidebar links.

## Updating later

Edit files in `wiki-pages/`, copy the updated Markdown into the separate Wiki
clone, then commit and push from that clone. Keep the Wiki consistent with the
source repository, especially when API routes, environment settings, or
startup commands change.
