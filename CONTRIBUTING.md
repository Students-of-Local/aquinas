# Contributing to Aquinas

Contributions that sharpen academic rigor, expand verified open-source catalogs, tighten citation checks, or improve active learning are welcome.

## Standards for pull requests

1. **One concern per pull request.** Keep changes focused and reviewable (ideally under 400 changed lines).
2. **Skill writing standards:**
   - Every `skills/<name>/SKILL.md` has valid YAML front matter (`name` matching its directory, `description` starting with `Use when` and under 1024 characters naming triggering situations rather than summarizing the workflow).
   - Every operational step ends on a verifiable completion criterion.
   - Keep prose in plain, direct American English with zero em or en dashes (U+2014 or U+2013).
3. **Zero private information.** Never include personal names, personal domains, private hosts, local filesystem paths, credentials, or real student records.
4. **Zero fabricated citations or URLs.** Every scholarly reference, open textbook link, or license note added to `references/` must be verified directly on the publisher or repository page.
5. **Keep root `SKILL.md` synced.** Whenever you edit `skills/aquinas/SKILL.md`, copy it byte-identically to the repository root `SKILL.md`.

## Run checks locally before opening a PR

```bash
python3 scripts/check.py
python3 -m unittest discover -s tests
```

Both commands must exit `0` with zero errors.
