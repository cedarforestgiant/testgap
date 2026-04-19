# TestGap

`TestGap` is a small developer tool for the hackathon's Testing & Debugging track.
It scans a repository for Python source files that do not appear to have matching tests,
then suggests or scaffolds test files.

This is a good first hackathon project because it is:

- small enough to finish in 30-90 minutes
- useful enough to demo live
- easy to extend into a stronger second version
- fully open source from the start

## What it does

- scans a repo for Python source files
- ignores test files, caches, virtualenvs, and IDE folders
- detects common test naming patterns
- reports files that look untested
- scaffolds placeholder `unittest` files for missing coverage

## Fast demo

From the project root:

```bash
python3 -m unittest discover -s tests
python3 -m testgap.cli scan .
```

At this point, the repo should report that all discovered Python source files have tests.
To demo scaffolding, point `TestGap` at a small sample repo or create a scratch folder with an
untested `.py` file.

## IntelliJ walkthrough

1. Open this folder in IntelliJ IDEA.
2. If IntelliJ asks about Python support, install or enable the Python plugin.
3. Set the interpreter to your local `python3`.
4. Open `testgap/scanner.py` and `tests/test_scanner.py`.
5. In the terminal tool window, run:

   ```bash
   python3 -m unittest discover -s tests
   python3 -m testgap.cli scan .
   ```

6. Ask Codex for one focused change at a time. Good starter prompts:

   - `Add JSON output to the scan command.`
   - `Add support for JavaScript test naming patterns.`
   - `Write a test for cli.py.`
   - `Turn scaffold into a safe --write command with overwrite protection.`

## How to pitch it

One-line pitch:

`TestGap helps developers close test coverage gaps faster by finding untested modules and generating test starting points directly from the IDE.`

Track:

`Problem Statement Two: Testing & Debugging Code`

Demo flow:

1. Run `scan` on the repo and show an untested module.
2. If the repo is fully covered, create a tiny scratch repo with an untested Python file.
3. Run `scaffold --dry-run` and show the proposed test path.
4. Run `scaffold` to create the placeholder test.
5. Open the generated test in IntelliJ and use Codex to finish it.

## Push to GitHub

If this is your first repo, run:

```bash
git init
git add .
git commit -m "Initial TestGap prototype"
gh repo create testgap --public --source=. --push
```

If `gh` is not installed, create an empty GitHub repo in the browser and run:

```bash
git remote add origin git@github.com:YOUR_USERNAME/testgap.git
git branch -M main
git push -u origin main
```

## Best next upgrades

If you have another hour after the warm-up, do one of these:

- add JavaScript and TypeScript support
- add a JSON report so CI can consume the output
- turn the scanner into a simple IDE action or script runner config
- rank missing tests by churn or risk
- let Codex fill in generated test cases from a source file

That is enough to turn this from a warm-up into a credible first hackathon submission.
