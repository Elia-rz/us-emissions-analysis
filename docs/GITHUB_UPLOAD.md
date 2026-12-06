# Put this project on GitHub

Suggested repository name: **em624-us-emissions-analysis**

Suggested description:

> EM 624 course project exploring U.S. facility emissions, population, electricity rates, and fuel use with Python, pandas, and visualization.

1. Unzip the project download.
2. Sign in at [GitHub](https://github.com/) and create a new repository with the suggested name. Choose public if you want it on your portfolio. Leave the options to add a README, license, or gitignore unchecked; the project already includes its own README and gitignore.
3. Open the new repository's upload page using **uploading an existing file**. For an existing repository, use **Add file → Upload files**.
4. Open the extracted project folder. Drag **the contents inside it** into the upload area: `analysis.py`, `README.md`, the `data` folder, and the other files and folders. Uploading the outer project folder would put the README one level too deep. Upload the extracted files, not the ZIP itself.
5. Enter a commit message such as `Add EM 624 emissions exploration project` and commit.
6. Open the repository's main page and confirm the README and its images appear.

The `.gitignore` file may be hidden in Finder. On a Mac, Command + Shift + period toggles hidden files. If that shortcut does not work, the terminal method below includes it automatically.

## Terminal option

Run from inside the extracted project folder. Replace `YOUR_USERNAME` with your GitHub username and create the empty remote repository first.

```bash
git init -b main
git add .
git commit -m "Add EM 624 emissions exploration project"
git remote add origin https://github.com/YOUR_USERNAME/em624-us-emissions-analysis.git
git push -u origin main
```

GitHub may prompt for authentication through your configured credential manager. This archive has no embedded Git history or remote URL; these commands create your own history when you upload it.
