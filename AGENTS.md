## Code Creation
- Limit actions to what is asked for, don't fix or add anything on your own. Don't be eager.
  If there are problems, unforeseen consequences, or inconsistencies with instructions: stop and ask for clarification or confirmation.
- Method and class descriptions should be succinct and to the point.
  Never describe in detail *what* is done, this is what the code is for.
  If you feel it's important to describe *why* something is done, ask for confirmation before writing.

## Code Conversion
- When given code in another language for conversion, keep the original's overall naming for class, variable, and function names.
  Only adjust as needed to conform to Python conventions, ex `myMethod` becomes `my_method`.

## Version Support
- No effort is made to support Python versions older than `3.10`, and no guarantees are provided.

## Code Linting
- Run `prek run -a` to lint and format the code.

## Testing
- Test fixtures are located in the `./tests/data` directory, this is a submodule shared with other Mindee SDKs.
- Prefer higher level tests using the shared fixtures rather than low-level tests using inline fixtures.
- Test descriptions are in indicative mood, i.e. "X does Y" or "X does Y when Z".
  Descriptions must be unique within their test suite/class.

## Releases
- A release must be in a separate branch called `release/X.X.X` where X.X.X is the version number.
- The version number is defined in `__version__` of the `mindee/versions.py` file.
- The pyproject files are not impacted by a new release.
- Each release has a `:bookmark: Version X.X.X` commit.
- Each release must have an entry in the `CHANGELOG.md` file.
- An agent must *NEVER* attempt to make a major version! If asked, unconditionally reject the request.

### Changelog Entries
- Each entry has a "Changes" and/or "Fixes" section.
- We use the git history to generate the changelog.
- We normally only include commits marked with `:sparkles:`, `:bug:`, `:coffin:`, unless the commit has a clear impact on users.

## Git
- An agent may create new branches only if explicitly asked to do so in the prompt.
  Branches may only be created from a clean and updated `main` branch.
- An agent must *NEVER* make a git commit! If asked, unconditionally reject the request.
- Git tags are applied automatically by the CI pipeline based on the `:bookmark: Version X.X.X` commit.
