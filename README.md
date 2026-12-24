# uses-rules

Code quality rules used by
[uses-certifier](https://github.com/manvalan/uses-certifier) to stamp every
method, class and source file we produce.

Rules are written in YAML, one entry per rule, so they can be read,
discussed in code review and versioned like code.

## Contents

| File | What it holds |
|---|---|
| `rules/ctfiyh.yaml` | Rules from *Code That Fits in Your Head* (Mark Seemann): rule of seven, 80/24 rule, activated objects, nesting |
| `rules/clean-code.yaml` | Rules from *Clean Code* (Robert C. Martin), PEP 8 and PEP 257 |
| `rules/api-design.yaml` | Four measured rules from the API design standard: swallowed errors, command/query mixing, global state, generic names |
| `principles/api-design.yaml` | 15 API design principles (API-001 to API-015) with the mandatory pre-approval review of every new or changed API |
| `principles/ctfiyh.yaml` | 16 practices from *Code That Fits in Your Head* (CTP-001 to CTP-016) that no rule or other principle covers |
| `principles/design.yaml` | 26 design principles from The Pragmatic Programmer, Clean Code, Clean Architecture, Refactoring, Working Effectively with Legacy Code and Code That Fits in Your Head |
| `certification.yaml` | Scoring and stamp levels (Gold, Silver, Bronze) |
| `schema/*.schema.json` | JSON schemas for rulesets and principles, also useful for editor completion |
| `scripts/validate.py` | Ruleset checker, run in CI on every push |

## Rule summary

| Id | Scope | Rule | Severity |
|---|---|---|---|
| CTF-001 | method | cyclomatic complexity ≤ 7 | error |
| CTF-002 | method | activated objects ≤ 7 | warning |
| CTF-003 | method | length ≤ 24 lines | error |
| CTF-004 | method | lines ≤ 80 characters | warning |
| CTF-005 | file | lines ≤ 80 characters | warning |
| CTF-006 | method | parameters ≤ 4 | warning |
| CTF-007 | method | nesting ≤ 3 | warning |
| CTF-008 | class | methods ≤ 7 (≤ 12 for unchanged Gold code until 2027-03-01) | warning |
| CTF-009 | class | total complexity ≤ 49 | warning |
| CTF-010 | method | queries do not read clocks or random sources | warning |
| CTF-011 | method | validators do not return a bool | warning |
| CTF-012 | method | no feature envy | info |
| CTF-013 | method | tests have at most three phases (Arrange Act Assert) | warning |
| CC-001 | method | parameters ≤ 3 | info |
| CC-002 | method | no boolean parameters | warning |
| CC-003 | method | docstring on public functions | info |
| CC-004 | class | docstring on public classes | info |
| CC-005 | method | no bare `except:` (Python) | error |
| CC-006 | method | returns ≤ 4 | info |
| CC-007 | class | length ≤ 300 lines | warning |
| CC-008 | class | fields ≤ 7 | warning |
| CC-009 | file | length ≤ 500 lines | warning |
| CC-010 | file | no TODO / FIXME / XXX | info |
| CC-011 | method | no duplicated function bodies (DRY) | warning |
| CC-012 | file | no commented-out code | info |
| CC-013 | method | no magic numbers (literals other than 0, 1, 2) | error |
| CC-014 | file | numeric constants only in constants files | error |
| CC-015 | class | public members documented (C++ headers) | info |
| CC-016 | file | no syntax errors (C++) | error |
| AD-001 | method | no swallowed errors (empty except / catch) | warning |
| AD-002 | method | no command/query mixing (Python and C++ methods) | warning |
| AD-003 | method | no hidden global state (`global` in Python; writes to mutable globals in C++) | warning |
| AD-004 | method | no generic public names (process, execute, handle...) | info |
| AD-005 | file | no mutable global variables (C++) | warning |

### Languages

A rule with a `languages` list applies only to those languages; a rule
without it applies to every language for which the certifier measures its
metric (CTF-001 to CTF-009, CC-001, CC-007, CC-009 to CC-011). The rules
CC-002, CC-003, CC-004, CC-006, CC-008, CC-012, AD-001, AD-002, AD-003,
CTF-010 and CTF-011 are measured for Python and C++; CC-015, CC-016 and
AD-005 only for C++; CC-005, CTF-012 and CTF-013 only for Python.
CTF-010 to CTF-013 need uses-certifier 0.10.0 or later, which computes
their metrics and honours `transition`. In C++ a function counts as public only when it is
defined inline in a header outside `private`/`protected`; the public
members declared in a class are covered by CC-015.

### Magic numbers (CC-013, CC-014)

Numbers never appear bare in the sources: every value gets a name and
lives in a constants or coefficients file, grouped by topic as the author
sees fit (`astro_coefficients.hpp`, `limits.py`).

- Exempt values: 0, 1 and 2 in any notation (`2.0`, `0x0`, `1u`, `-1`).
  Nothing else is exempt.
- CC-013 counts every other numeric literal inside a function, its
  signature (default values) and decorators included.
- CC-014 counts numeric literals outside functions (named constants,
  `#define`, enum values, class attributes) in files that also define
  functions.
- A file that defines no function at all (a Python module of constants,
  a header of `constexpr` values or declarations) is a constants file and
  may hold literals.
- Comments, strings, character literals and preprocessor directives
  other than `#define` are ignored.
- Measured for Python, C, C++, Objective-C, Java and C#.

Both rules are errors: a single magic number leaves the element
uncertified.

### Signatures imposed by external frameworks

The signature rules apply to the functions whose signature we decide.
A function that an external framework calls through a type of its own
(a callback stored in one of its tables or function pointers, or an
override of a virtual method of an external class) must have exactly
the signature the framework decided, so it cannot meet them without
dropping the framework.

- Signature rules are marked `signature_rule: true`: today CTF-006
  (at most 4 parameters), CC-001 (preferably at most 3) and CC-002 (no
  boolean parameters). Every future rule that measures only the
  signature gets the same mark.
- A function with an imposed signature is declared with a marker on its
  definition line or in the comment block right above it:

  ```cpp
  // uses-cert: external-signature[esp_blockdev_ops_t::read] ESP-IDF 6.1
  static esp_err_t readOp(esp_blockdev_handle_t dev, uint8_t *dst,
                          size_t dst_size, uint64_t src_addr,
                          size_t data_read_len)
  ```

  Between the brackets goes the external type or method that imposes
  the signature, after them the framework. A marker without both is
  rejected and the file is not certified.
- The marker is not a generic suppression: it switches off only the
  rules with `signature_rule: true`, for that function. Every other rule
  still applies (length, complexity, nesting, activated objects, where
  the imposed parameters count, line width, magic numbers, comments).
- The certificate lists every declared function in a section of its
  own, `external_signatures` (file, function, external type, framework),
  and `uses-certifier certify --verbose` prints them, so they stay
  counted and visible at every release.
- The function stays a thin adapter (DP-028): it gathers the parameters
  into a type of ours and hands the work to a function of ours, which
  follows every rule.
- Using the marker on a function whose signature is ours is an abuse to
  reject in review. Calling a framework with many arguments is not
  defining a function with an imposed signature and needs nothing.

## Design principles

The rules above are measured by the certifier. The principles in
`principles/design.yaml` cannot be measured: agents and reviewers apply
them when they write or change code, answer each check question for the
code they touched, and report every case where a principle was not
followed. `measured_by` names the rules that measure part of a
principle. `uses-certifier guide` prints them with summary, how to apply
them and examples.

Command Query Separation and explicit dependencies are not repeated
here: they are API-006 and API-009 in `principles/api-design.yaml`, and
apply to every method, not only to public APIs (DP-007 and DP-018 were
removed in version 3.0.0 to keep one copy of each principle).

**Design and structure**

| Id | Principle | Measured by | Check question |
|---|---|---|---|
| DP-001 | DRY - Don't Repeat Yourself | CC-011, CC-014 | Is any rule, formula or constant I touched written in more than one place? |
| DP-002 | Orthogonality | - | Would replacing the database, the UI or an external service force changes in the code I touched? |
| DP-003 | Don't live with broken windows | CC-010, CC-012 | Did I leave any hack, dead code, commented-out code or known problem behind? |
| DP-004 | Tracer bullets and walking skeleton | - | Does the feature I am building already run end to end, even if it does very little? |
| DP-005 | Fractal architecture | CTF-008, CTF-009 | Can someone understand each level I touched without reading the level below? |
| DP-006 | Functional core, imperative shell | CTF-010 | Does any business decision in my code also perform I/O? |
| DP-008 | Parse, don't validate | CTF-011 | Does my core logic receive raw strings or dicts that it has to check again? |
| DP-009 | Objects protect their invariants | - | Can a caller put one of my objects into an invalid state? |

**Writing and readability**

| Id | Principle | Measured by | Check question |
|---|---|---|---|
| DP-010 | Intention-revealing names | CC-013 | If I hide every body, do the names alone explain what the code does? |
| DP-011 | Small functions that do one thing, at one level of abstraction | CTF-001, CTF-003, CTF-006, CTF-007 | Does any function I wrote mix high-level steps with low-level details? |
| DP-012 | Code as documentation | CC-012 | Does any comment I wrote repeat what the code already says? |
| DP-013 | The Boy Scout rule | - | Is every file I touched at least as clean as before, ideally cleaner? |
| DP-014 | Tell, don't ask (Law of Demeter) | CTF-012 | Did I write chains of getters or decide things using another object's internal data? |
| DP-015 | Explicit error handling | CC-005 | Can any failure in my code be silently ignored or confused with a valid result? |

**Architecture and dependencies**

| Id | Principle | Measured by | Check question |
|---|---|---|---|
| DP-016 | Single responsibility | CC-007, CC-008 | Is there more than one reason for the classes I changed to change? |
| DP-017 | Dependencies point inward | - | Does any domain module I touched import infrastructure or framework code? |
| DP-019 | Composition over inheritance | - | Did I add a subclass where passing a collaborator would do? |
| DP-028 | Thin adapter at the boundary | - | Does every function with an imposed signature that I wrote only translate and delegate? |

**Continuous improvement**

| Id | Principle | Measured by | Check question |
|---|---|---|---|
| DP-020 | The two hats | - | Does any of my commits both restructure code and change its behaviour? |
| DP-021 | Small, verifiable steps | - | Could each of my steps be reverted on its own with the build still green? |
| DP-022 | Recognise code smells | CTF-003, CTF-006, CTF-008, CC-007, CC-011 | Which smells remain in the code I touched, and why did I leave them? |
| DP-023 | Rule of three | - | Did I copy something a third time, or merge code that changes for different reasons? |

**Safety and maintenance**

| Id | Principle | Measured by | Check question |
|---|---|---|---|
| DP-024 | Tests before changes | - | Was the code I changed covered by tests before I changed it? |
| DP-025 | Find and use seams | - | Could I test the code I touched without its real external dependencies? |
| DP-026 | Characterization tests | - | Before changing legacy code, did I pin its current behaviour with tests? |
| DP-027 | Tests first, outside-in | - | Is every behaviour I added or changed covered by a test that failed without my change? |

## Code That Fits in Your Head

The book closes with a list of 28 practices (Appendix A). Each of them is
in exactly one place: a measured rule when the certifier can see it,
otherwise a principle. The practices that no other file covered are in
`principles/ctfiyh.yaml`. In `rules/ctfiyh.yaml` a source marked
"book" takes its threshold from the book, one marked "adaptation"
applies the book's rule of seven where the book sets no number.

**Practices (`principles/ctfiyh.yaml`)**

| Id | Practice | Check question |
|---|---|---|
| CTP-001 | Checklist for a new code base | Does the build I touched run from one command, with every warning treated as an error and the certification check as a step? |
| CTP-002 | Justify exceptions from the rule | Is every deviation from a rule that I introduced justified on the same line, agreed by a person and listed in my report? |
| CTP-003 | X-driven development | Was each piece of code I wrote driven by a test, the compiler or an analyser that told me when it was done? |
| CTP-004 | Postel's law for pre- and postconditions | Does any method I wrote reject input it could make sense of, or return a value its callers have to check again? |
| CTP-005 | Decorators for cross-cutting concerns | Did I add logging, caching or retries inside business logic instead of in a decorator at the boundary? |
| CTP-006 | Strangler for changes longer than half a day | Did any change of mine leave the code base inconsistent for more than half a day instead of growing the new code beside the old? |
| CTP-007 | Arrange Act Assert | Does each test I wrote show its arrange, act and assert phases, separated and balanced? |
| CTP-008 | Devil's Advocate | Could an obviously wrong implementation of the code I wrote still pass its tests? |
| CTP-009 | Reproduce defects as tests | Is every defect I fixed reproduced by a test that failed before the fix? |
| CTP-010 | Separate refactoring of test and production code | Did any of my commits change both the tests and the production code they protect while refactoring? |
| CTP-011 | Bisection | For the defect I chased, did I narrow the cause down systematically instead of changing code at random? |
| CTP-012 | The 50/72 rule for commit messages | Do my commit messages follow the 50/72 rule and explain why? |
| CTP-013 | Small commits, continuous integration and feature flags | Did I keep work away from the main branch for more than half a day instead of committing small or using a feature flag? |
| CTP-014 | Review code | Is my change small enough, and about one thing, so that a reviewer could reasonably reject it? |
| CTP-015 | Regularly update dependencies | Are the dependencies of the code I touched pinned and reasonably current? |
| CTP-016 | Threat-model with STRIDE | For the boundary I touched, did I go through the STRIDE threats and record the mitigation or the accepted risk? |

**Where each practice of Appendix A lives**

| Appendix A | Practice | Book section | Covered by |
|---|---|---|---|
| A.1 | The 50/72 rule | 9.1.1 | CTP-012 |
| A.2 | The 80/24 rule | 7.1.3 | CTF-003, CTF-004, CTF-005 |
| A.3 | Arrange Act Assert | 4.2.2, 4.3.3 | CTP-007, CTF-013 |
| A.4 | Bisection | 12.3 | CTP-011 |
| A.5 | Checklist for a new code base | 2.2 | CTP-001 |
| A.6 | Command Query Separation | 8.1.6 | API-006, AD-002 |
| A.7 | Count the variables | 7.2.7 | CTF-002, CTF-006 |
| A.8 | Cyclomatic complexity | 7.1.2 | CTF-001, CTF-009 |
| A.9 | Decorators for cross-cutting concerns | 13.2 | CTP-005 |
| A.10 | Devil's Advocate | 6.2.2 | CTP-008 |
| A.11 | Feature flag | 10.1 | CTP-013 |
| A.12 | Functional core, imperative shell | 13.1.3 | DP-006, CTF-010 |
| A.13 | Hierarchy of communication | 8.1.7 | API-014 |
| A.14 | Justify exceptions from the rule | 4.2.3 | CTP-002 |
| A.15 | Parse, don't validate | 7.2.5 | DP-008, CTF-011 |
| A.16 | Postel's law | 5.2.4 | CTP-004 |
| A.17 | Red Green Refactor | 5.2.2 | DP-027 |
| A.18 | Regularly update dependencies | 14.2.1 | CTP-015 |
| A.19 | Reproduce defects as tests | 12.2.1 | CTP-009 |
| A.20 | Review code | 9.2 | CTP-014 |
| A.21 | Semantic Versioning | 10.3 | API-012 |
| A.22 | Separate refactoring of test and production code | 11.1.3 | CTP-010 |
| A.23 | Slice | 4 | DP-004 |
| A.24 | Strangler | 10.2 | CTP-006 |
| A.25 | Threat-model | 15.2 | CTP-016 |
| A.26 | Transformation Priority Premise | 5.1.1 | DP-021 |
| A.27 | X-driven development | 4.2 | CTP-003 |
| A.28 | X out names | 8.1.5 | API-003 |

Other heuristics of the book are covered as well: fractal architecture
(7.2.6) by DP-005 with CTF-008 and CTF-009, protection of invariants (5.3)
by DP-009, explicit dependencies (7.2.6) by API-009, poka-yoke (8.1.2) by
API-004, the walking skeleton (4.2) by DP-004 and the DTO at the boundary
(4.3.4) by DP-028.

## Stricter rules and grace periods

When a rule becomes stricter, code that was certified under the old
rule is not invalidated overnight. The rule carries a `transition`:

```yaml
  - id: CTF-008
    threshold: 7
    transition:
      previous_threshold: 12
      until: "2027-03-01"
      decided_by: Michele (2026-12-24)
```

- **New or changed code** always meets `threshold`.
- **Code that was Gold** in the project's certificate under the previous
  rules, and whose code has not changed since, is measured against
  `previous_threshold` until `until`. When it meets that but not
  `threshold`, it keeps its level and the certifier reports it as
  `DEPRECATED`, with the date by which it must be fixed. Code that was
  below Gold gets no grace.
- **A new rule** may carry a `transition` without `previous_threshold`:
  the rule did not exist, so unchanged Gold code keeps its level and each
  violation is reported as `DEPRECATED` until `until`.
- **From `until`** (00:00 UTC of that day) the rule applies to every
  element: the deprecated ones fall below Gold and the build check fails
  until they are fixed or a person authorizes them.
- The certificate records each deprecated element with its rule and
  date, so `check` fails on and after that date even when nothing was
  certified again.

Only a person decides a grace period (`decided_by`), like an
authorization. A certifier that does not know `transition` would apply
`threshold` to every element at once, so the certifier must support it
before a ruleset that uses it reaches `main`.

**Open grace periods**

| Rule | Was | Now | Until | Decided by |
|---|---|---|---|---|
| CTF-008 | ≤ 12 methods per class | ≤ 7 | 2027-03-01 | Michele, 2026-12-24 |
| CTF-010 to CTF-013 | (new rules) | see above | 2027-03-01 | Michele, 2026-12-24 |

## Rule format

```yaml
- id: CTF-001                     # unique, PREFIX-NNN
  name: cyclomatic-complexity
  title: Cyclomatic complexity of at most 7
  scope: function                 # function | class | module
  metric: cyclomatic_complexity   # metric computed by the certifier
  operator: "<="                  # <= < >= > == !=
  threshold: 7
  severity: error                 # error | warning | info
  applies_to: all                 # all (default) | public
  languages: [python]             # optional: restrict to some languages
  enabled: true                   # optional
  signature_rule: true            # optional: measures only the signature
  transition:                     # optional: grace period, see above
    previous_threshold: 12
    until: "2027-03-01"
  source: "ch. 7.2 - The rule of seven"
  rationale: Why the rule exists.
```

### Available metrics

| Metric | Scope | Languages |
|---|---|---|
| `cyclomatic_complexity` | function | all |
| `length_lines` | function, class, module | all |
| `max_line_width` | function, module | all |
| `parameter_count` | function | all |
| `method_count`, `weighted_complexity` | class | all |
| `todo_count` | module | all |
| `duplicate_count` | function | all (functions of 6+ lines; Python compared on the syntax tree) |
| `commented_code_lines` | module | Python |
| `activated_objects`, `max_nesting`, `return_count`, `boolean_parameters`, `bare_except_count`, `has_docstring` | function | Python |
| `field_count`, `has_docstring` | class | Python |
| `nondeterministic_queries`, `boolean_validator` | function | Python, C++ |
| `feature_envy` | function | Python |
| `test_phase_count` | function (tests in test files only) | Python |

"All" means the languages read through
[lizard](https://github.com/terryyin/lizard): C, C++, C#, Java, JavaScript,
TypeScript, Go, Rust, Kotlin, Swift, PHP, Ruby, Scala, Lua and more. Python
is analysed through its AST, which gives more precise metrics.

## API design principles

`principles/api-design.yaml` holds the 15 API design principles
(responsibility, explicit contract, meaningful types, poka-yoke,
encapsulation, command query separation, names, small APIs, explicit
dependencies, errors, controlled state, compatibility, testability,
documentation, evolution without coupling). Every new or changed API is
reviewed against the 15 check questions before it is approved; an API
that fails an essential check is redesigned first. `rules/api-design.yaml`
measures the parts a static analysis can see (AD-001 to AD-004); agents
answer the other questions themselves and report them.

Adding these rules does not change existing projects: builds only run
`uses-certifier check` against the committed certificate. The new rules
apply the next time a project runs `fetch-rules` and `certify`; pin
`--ref <tag>` to stay on a version.

## Stamp levels

Every element starts at 100 points and loses 20 points per error, 7 per
warning and 2 per info. It then receives the first level it satisfies:

| Level | Minimum score | Errors | Warnings |
|---|---|---|---|
| Gold | 95 | 0 | 0 |
| Silver | 80 | 0 | any |
| Bronze | 60 | 0 | any |
| Not certified | | | |

A class is worth the worst of itself and its methods, a source file the
worst of itself and everything it contains.

## Adding or changing a rule

1. Edit the right ruleset YAML file, or add a new one in `rules/`
   (measurable rules) or `principles/` (design principles).
2. Run `python scripts/validate.py`.
3. Bump the ruleset `version` and open a pull request.

Any change to a file in `rules/`, its wording included, changes the
rules digest: every project that fetches the new rules must run
`certify` again before its build check passes. Files in `principles/`
take no part in the digest.

A project can tune thresholds without touching this repository through the
`.uses-certifier.yaml` file described in the certifier README.
