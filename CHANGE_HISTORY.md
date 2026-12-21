# Change History

## 26.12.21

* **Enhancement: `${VAR:+word}` and `${VAR+word}` Expansion** - `:+` emits `word` only when the variable is set and non-empty; `+` emits it when the variable is set, even if empty. Otherwise the expression disappears, so a command such as `login ${USER:+--username "$USER"} ${PASS:+--password "$PASS"}` only includes the flags that have values. The variable is looked up in the `.myCommands` files first (including `.myCommands.user`, `[IF]` blocks, and nested references), then the environment. The word may contain spaces, quotes, `$VAR`, nested `${...}` and a `}` inside quotes. Also supported for positional (`${1:+--flag $1}`) and named (`${name:+--n $name}`) arguments. Escaped `\${...}` references still pass through to the shell.
* **Fix: Conditions No Longer See Internal Variables** - Conditional checks now treat only exported variables as environment values, so MyCE's own internal variables are no longer mistaken for user data.

## 26.11.25

* **Enhancement: Allow-List for Local Variant Files** - Only `.myCommands.local` and `.myCommands.user` variants are loaded by default. Other suffixes (such as `.example` or `.bak`) are ignored unless listed in `MY_ALLOW_SUFFIXES` (space or comma separated).
* **Enhancement: `my:ignore` Marker** - Any config file whose first line is a comment containing `my:ignore` (`#`, `;`, `//`, etc.) is skipped.
* **Fix: Colon-Style Arguments Stay Positional** - An argument such as `announcement:delete` is only treated as a named parameter when the command template references that name; otherwise it is passed through in its original position.

## 26.11.20

* **Fix: Nested Defaults in Positional Arguments** - A default that contains its own `${...}`, such as `${1:-${HTTP_PORT:-8080}}`, is now replaced as a whole when an argument is passed. Before, a stray `}` was left behind. Escaped references such as `\${1:-def}` and `\${name:-def}` now stay literal.
* **Fix: Arguments Inside Single-Quoted Shell Text** - Argument references inside single quotes, such as `'${1}'`, now expand to the passed value instead of staying literal. Escape a reference as `\$1` to pass it through unchanged to the target program. Documented safe positional-argument forwarding for `sh -c`.

## 26.11.3

* **Fix: Self-Referencing Variable Defaults** - A definition such as `CONTAINER_ENGINE=${CONTAINER_ENGINE:-podman}` no longer stops expansion of remaining `$VAR` references (e.g. `$PHP_CONTAINER`) in commands like `${composer} install`.
* **Fix: Conditional Variable Expansion** - Conditional checks now resolve the final config value, nested variable references, and Bash-style `-`/`:-` defaults safely, including environment values and `.myCommands.user` overrides.

## 26.11.2

* **Security: Privileged Update No Longer Sources User Startup Files** - `my update` elevates with an explicit environment (no `sudo -E`) and `MYCE_RUNCOM=false`. When MyCE runs as root, it sources the run commands file only if it is root-owned, not a symlink, and not group/world-writable.
* **Security: Safe Include Path Expansion** - Include paths now support literal paths, leading `~`, and simple environment-variable references without shell evaluation; unsupported shell syntax is rejected, and recursive include cycles are skipped.
* **Security: Runtime Arguments Are Not Reparsed as Shell Code** - Positional and named argument values are expanded as data, preventing shell syntax supplied at invocation time from becoming executable while retaining shell syntax in trusted command definitions.

## 26.10.21

* **Enhancement: Long-Form Options and Help Handling** - Added `--list`, `--all`, `--descriptions`, `--values`, and `--values-expanded` as long-form alternatives for `list` options, plus `--help`
* **Enhancement: MyCE Agent Skill Installer** - Added `my update agent-skill` to install or update the skill from a local copy when available, or download it from GitHub otherwise
* **Portability: Bash Requirements and macOS Compatibility** - Switched to an environment-based Bash shebang, added a clear Bash 4+ requirement with macOS installation guidance, and adjusted command flags for compatibility

## 26.9.8

* **Enhancement: Reserved `[MYCE]` Metadata Section** - Added support for a dedicated `[MYCE]` section in `.myCommands` files. Keys in the section are treated as configuration metadata only, and never enter the normal command registry. Supported keys are the documented environment-variable aliases `NO_ANSI`, `FILE_NAME`, `COLUMN_WIDTH`, and `RUNCOM`, using the same semantics as `MYCE_NO_ANSI`, `MYCE_FILE_NAME`, `MYCE_COLUMN_WIDTH`, and `MYCE_RUNCOM`. When an equivalent `MYCE_*` environment variable is already set, that environment value remains highest-precedence.
* **Enhancement: Expanded Alias Definitions in `list`** - Added `my list -vv` to recursively expand referenced aliases in displayed command values
* Kept `my list -v` output unchanged so alias references remain visible when inspecting the original definition
* **Enhancement: ANSI Output Styling** - Added colorized output for list entries, dry-run previews, `definition`, and the trailing `@` shorthand, with distinct styling for paths, descriptions, values, and references
  * Added `--no-color` for one-time disabling and `MYCE_NO_ANSI` for persistent user-level disabling
  * Completion scripts explicitly use `--no-color` when querying commands

## 26.9.1

* **Shell-Aware Update Completion Setup** - `my update` now detects the active shell more reliably and installs the correct auto-completion for zsh or bash, even when launched through `sudo` or from a non-default shell session
* **Documentation: ZSH Completion Setup for Default Installations** - Clarified the setup steps for users whose system shell is bash but who run zsh interactively; completion now explicitly requires `autoload -Uz compinit && compinit` and a file named `_my` in a directory on `$fpath`
* **Docs: Non-Default Shell Guidance** - Added explicit notes that zsh completion must be enabled from a zsh session, and that `my update` should be run from zsh when the user wants zsh completion rather than bash completion

## 26.8.12

* **BugFix: `definition` / `@` Missing Output** - `get_key_definition` was bypassing the already-populated `commandLocations` map and re-parsing files with an incomplete parser; it now uses the pre-built maps populated by `load_my_custom_files` + `evaluate_conditionals`
* **Enhancement: All Conditional Branches in `definition`** - Non-matching conditional branches are now also recorded in `commandAllLocations` so `my definition <key>` and the `@` suffix show every source location where a key is defined, not just the winning branch
* **BugFix: Nested Named Defaults Left Trailing `}`** - Named parameter substitution for `${name:-default}` now correctly handles nested defaults like `${branch:-${1:-hotfix}}` without leaving a trailing brace when called with named args (for example `branch=foo`)
  * Replaced regex-based named default replacement with brace-balanced parsing in template argument substitution
  * Added regression coverage for named, positional fallback, and literal default paths

## 26.7.31

* **BugFix: Duplicate Definitions** - Reading `.myCommands` variant files (e.g. `.myCommands.va`) no longer produces duplicate entries in `definition` and `@` output
* **BugFix: Command Substitution in Command Values** - Command values consisting of a command substitution with no path separator (e.g. `$(command -v echo)` or `` `command -v echo` ``) no longer fail with "Unknown key or command"
  * `runCMD` pre-validation now skips any first word containing `$(` or a backtick, letting bash resolve the substitution at execution time
  * Previously these values fell into the `type -t` validation branch, which failed on the literal unevaluated string and returned exit 127 before `eval` ran

## 26.7.24

* Added `-v` support to `my list` to include command definition values in output
* `my list -v` now supports and composes with existing list options:
  * `-d` to include descriptions
  * `-a` to include uppercase variables
* Updated verbose list formatting for readability:
  * key (and optional description) is printed on one line
  * value is printed on the next line indented, with `->` prefix

## 26.7.23

* **NEW FEATURE: Local File Overrides** - Added support for `.myCommands.<suffix>` files to allow user-specific command overrides without version control
  * `.myCommands.local`, `.myCommand.user`, etc. files are processed immediately after their corresponding main files in each directory
  * These local files are kept out of version control (add `**/.myCommands.*` to `.gitignore`) for user-specific customizations
  * Full integration with `definition` command and `@` syntax - shows which file provides the active definition
  * Supports same syntax as main files: aliases, variables, sections, conditionals, and includes

## 26.7.10

* **Nested Command Invocation Syntax** - Added support for invoking another MyCE key inline using `${key args...}` inside command values
  * Enables concise alias chaining without needing to call `my` explicitly in the value (for example: `indirect=${redirect Hello}`)
  * First token inside `${...}` is treated as the command key, remaining tokens are passed as positional arguments to that nested key
  * Nested references resolve recursively with a depth guard to prevent infinite loops in cyclic definitions
  * Missing nested keys are preserved as-is and passed through to shell evaluation

## 26.7.8

* Increased variable substitution max loop count to avoid claiming infinite loop detection on complex/long commands

## 26.7.6

* **BugFix: Named Parameter Delimiter Preservation** - When a named parameter (e.g. `key:value`) is not referenced in the command definition, it was being reconstructed with `=` instead of the original delimiter
  * Arguments using `:` delimiter (e.g. `my artisan log:test-prints`) now correctly pass through as `log:test-prints` instead of `log=test-prints`
  * The original delimiter (`:` or `=`) is now captured during argument extraction and preserved when passing unconsumed parameters through to the underlying command

## 26.6.30

* **Enhanced Word Extraction Parser** - Replaced simple `read -ra` word splitting with bash syntax-aware character-by-character parser
  * Now properly handles command substitution `$(...)` with parenthesis depth tracking
  * Supports backtick command substitution `` `...` ``
  * Respects single quotes `'...'` and double quotes `"..."` with separate state tracking
  * Handles process substitution `<(...)` and `>(...)` with parenthesis nesting
  * Properly processes escaped characters via backslash escaping
  * Supports complex parameter expansion patterns `${VAR}`, `${VAR:offset}`, `${VAR#pattern}`, etc.
  * Fixed critical bug with boolean variable handling causing "1: command not found" errors
  * Fixed regex syntax error in process substitution detection pattern
* **Test Updates** - Added 18 subshell test cases with 12 new edge case variations

## 26.6.26

* **BugFix: Argument Expansion with Braced Syntax** - Fixed `${@}` and `${*}` expansion when combined with positional arguments
  * Regex pattern now detects both `$@`/`$*` and `${@}`/`${*}` forms (previously only detected unbraced forms)
  * Both braced and unbraced forms now expand correctly to include all arguments
* **Added Regression Tests** - Enhanced test coverage for argument expansion edge cases
  * All 8 new tests verify that `$@`/`${@}`/`$*`/`${*}` expand to ALL args (including referenced ones), distinguishing from `$@+`/`${@+}`/`$*+`/`${*+}` which expand to remaining args only

## 26.6.22

* **NEW FEATURE: Named Parameters** - Added support for `key=value` and `key:value` syntax for cleaner, more readable command definitions
  * Both `=` and `:` delimiters supported: `name=John` or `name:John`
  * Quoted values preserve spaces: `name="John Doe"` or `name='John Doe'`
  * Default value syntax: `${name:-Guest}` provides fallback for unreferenced parameters
  * Unconsumed parameters (not referenced in command definition) pass through to underlying command
  * Positional arguments ($1, $2, etc.) and named parameters work together seamlessly

## 26.6.11

* **NEW FEATURE: Remaining Arguments Syntax** - Added `$@+` and `$*+` for referencing non-referenced arguments
  * When command uses `$1` and `$3`, then `$@+` expands to args 2 and 4+ (skips referenced positions)
  * `$@+` preserves word boundaries (separate args), `$*+` joins to single string
  * Supports braced forms: `${@+}`, `${*+}`
  * Respects bash escaping: `\$@+` not expanded
  * Useful for extracting specific args while forwarding remaining args unchanged

## 26.5.21

* BugFix: commands inside `[IF]...[ELSE IF]...[ELSE]...[FI]` conditional blocks are now parsed and applied correctly
* Fixed conditional branch handling so only the matching block merges definitions

## 26.5.11

* BugFix: Output of dryrun does not preserve escaped characters and ANSI control
* Updated test.py to handle `cwd` as an argument to run_test function call and set in subprocess instead of `chdir`

## 26.4.30

* Added support for Heredoc style using double quotes
  * This form removes whitespace and results in a single line
  * Triple Single quote Heredoc style tweaked to maintain all whitespace
* Updated line continuation form to trim whitespace
* Fixed but where line count reference does not account for multiline values
* Changed zsh completion script path to be stored in `/usr/local/share/zsh/site-functions/_my`

## 26.4.29

* **ZSH Completion Support** - Added zsh autocompletion via new `auto-complete/_my.zsh` file
  * Installs to `/usr/share/zsh/site-functions/_my` when running `my update` from zsh
  * Detects shell type at runtime and installs appropriate completion file
* **Completion Directory Renamed** - Renamed `bash-completion/` to `auto-complete/` for clarity
  * `my.bash` → bash completion file
  * `_my.zsh` → zsh completion file
* **Update Script Improvements** - Refactored `update_script` function to detect shell type
  * Checks `$ZSH_VERSION` and `$BASH_VERSION` to determine shell
  * Single code path for installation with shell-specific paths defined inline
* **Documentation Updates** - Updated README.md and AGENTS.md to reflect new completion file locations
* **New Command** - Added `zsh` command to launch zsh container with MyCE and completion pre-configured

## 26.4.24

* **Improved Error Handling** - Enhanced "command not found" error reporting by filtering stderr to show only relevant errors while suppressing script-sourced shell errors
* **Logging Improvements** - Fixed logging to properly direct verbose output to stderr while keeping standard output clean for piping and command substitution
* **Shell Quoting & Escaping** - Fixed variable expansion issues throughout the script with proper quoting for commands, paths, and variable references
* **Code Cleanup** - Removed unused variables and commented-out code from conditional block handling
* **Test Enhancements** - Improved `test.py` output handling to properly combine and match stdout/stderr in any order, with added test summary statistics

## 26.4.21

* **NEW FEATURE: Definition Preview Shorthand** - Added support for trailing '@' character to quickly preview command definitions
  * Commands ending with '@' (e.g., `my command @`) show where the command is defined in .myCommands files
  * Similar to the existing '?' dry-run syntax but displays definition information instead of command execution
  * Shows "No definition found" for commands that don't exist in any .myCommands file
  * Provides quick access to definition information without needing to use the separate `definition` command

## 26.4.11

* Fix to allow ANSI colors from executed commands to flow through to the current terminal while still providing a helpful error to the user for unknown commands

## 26.3.30

* **BugFix: Some commands missing in  `my list` output and not available for autocomplete** - Fixed grep pattern that was incorrectly excluding commands with uppercase endings
* **Test Coverage:** Added regression tests ensuring mixed-case commands appear in list while all-uppercase variables remain excluded
* **BugFix: Update action not working as expected**
  * Changes introduced recently for printing source and description during dry runs modified the runCMD function arguments.
  * Reverted to previous signature and updated how Source location and description are looked up when DRYRUN mode is enabled, reducing unnecessary parameter passing
* **BugFix: Conditional definitions in sections not working**
  * Conditional keywords treated as section headers preventing `definition` command from finding keys inside `[section]` blocks
* **BugFix: Multi-word values corrupted**
  * Multi-word definition values split incorrectly by switching to newline separator
* **BugFix: Condition evaluation broken**
  * Log output corrupting condition results by using global variable instead of command substitution

## 26.3.28

* **NEW FEATURE: Conditional Variable Definitions** - Added support for `[IF]...[ELSE IF]...[ELSE]...[FI]` blocks to conditionally define variables based on variable values
  * Allows environment-specific configurations, tool selection, and feature flags from a single `.myCommands` file
  * Supports multiple operators: `==` (equality), `!=` (inequality), `matches` (regex), and existence checks `[IF $VAR]` / `[IF !$VAR]`
  * Conditionals are evaluated after all `.myCommands` files are loaded, enabling child-directory variable overrides to affect parent-directory conditional behavior
  * Proper IF/ELSE IF/ELSE chain short-circuiting prevents multiple branches from executing
* Enhanced documentation with comprehensive conditional examples and use cases in README.md
* Added extensive test coverage for conditional feature including:
  * All operator types (equality, inequality, regex matching, existence checks)
  * All conditional branches (IF, ELSE IF, ELSE fallback)
  * Nested conditional structures with multiple decision paths
  * Variable override scenarios where child directories affect parent conditionals
  * Edge cases like pre-defined variables blocking conditional definitions
* Updated agent documentation (AGENTS.md and my-commands.agent.md) with:
  * Key/value naming conventions (ALL_CAPS for variables, lowercase for commands)
  * Conditional implementation details and gotchas discovered during development
  * Comprehensive test coverage guidelines
  * Debugging techniques for tracing conditional evaluation

## 26.3.26

* Added support for optional command descriptions in `.myCommands` files using `# description: <text>` comment syntax
* Descriptions appear in the output of the following:
  * Dry-run preview (`my key ?` or `my -d key`) shows SRC (file location), DESC (description if defined), and CMD
  * `my definition <key>` shows descriptions alongside each file's definition
  * `my list -d [PATTERN]` displays commands with their descriptions in a two-column format
* File-specific descriptions allow different `.myCommands` files to provide descriptions for commands with the same key without cross-file inheritance
* Fallback formatting for systems without the `column` utility ensures descriptions display correctly on all platforms

## 26.3.24

* Removed extra print when using trailing '?' (view command mode)

## 26.3.17

* Fixed bug for key values that referenced `$@` for substitution

## 26.3.16

* Fixed error message when invalid syntax usd for set command
* Refactored test.py to load test cases from different files for easier test management
* Exit when unknown option given
* Return error when no key given with `definition` action
* Added several test cases

## 26.3.6

* Work towards zsh compatibility

## 26.3.5

* BugFix: Positional Argument Substitution at the beginning of a command may fail
* BugFix: Variable substitution at the beginning of a command may fail
* Optimized while look to break when no progress was made on variable substitutions
* Shell state protection: The original IFS is now saved at script start and restored on exit (including interrupts/errors) to prevent accidental shell state corruption.

## 26.2.25

* Added special dry-run syntax - add ' ?' at the end of a command to print the command that would be executed

## 26.2.23

* Bugfix: Legacy named .myCommand file in the home directory was not found if executing outside of the home directory tree
* BugFix: `update` action prompts in a (hidden) sub shell to overwrite existing files
* Added support for grep pattern to `list` action to filter results (e.g., `my list partial`)

## 26.2.19

* Added support for multiline entries in the .myCommand file using a continuation character '\'
* Heredoc support using ''' to allow for easier readability of multiline entries
* Added Magic Constant `__DIRECTORY` to allow referencing the directory of the .myCommand file being processed
* BugFix: Lines with CRLF line endings cause parsing anomalies.
  * Added line ending detection and provide user-friendly warning message about it being skipped

## 26.2.14

* Enhanced `update` subcommand to support targeting a specific release tag

## 26.2.13

* Provides a user-friendly error message if the given command is not known, while allowing STD_ERR output from executed commands to be passed on.
* Changed to using `type` command for checking if utility exist.
* Sources the shell's rc file to allow aliases defined there to be used.
  * The file to source can be specified by setting 'MYCE_RUNCOM' (default is ~/.bashrc)
  * This can be disabled by setting 'MYCE_RUNCOM=false'

## 26.2.6

* Added support for hiding variables (all uppercase letters) defined in sections.
* `update` command now retrieves latest released instead of latest committed.
* bash-completion file installed if the expected directory exists

## 26.1.26

* Added support for `include <file>` statements.

## 26.1.5

* Changing naming from '.myCommand' to '.myCommands' (added 's') for clarity.
* For backwards compatibility, will still check for 'myCommand' files.
* Default command file name can be overridden by defining 'MYCE_FILE_NAME' variable.
* Default column width for 'list' command can be overridden by defining 'MYCE_COLUMN_WIDTH' variable.

## 25.12.18

* BugFix: Nested substitutions not handled correctly
* BugFix: Positional arguments not handled correctly

## 25.12.10

* BugFix: Infinite loop possible when an expanded reference contains a variable that was already expanded

## 25.12.9

* Added support for default values in variable references (e.g., ${VAR_NAME:-default})

## 25.11.7

* Added `definition <key>` command
* Removed duplicate processing of .myCommand in user's home directory
* Dry-run output now escapes \n instead of interpretting as a new line
* Added COLUMN_WIDTH variable to reduce column width when printing list
* Added `-a` option to `list` command to include variables in output (for auto-complete)

## 24.11.28

* Added 'help' output and additional log output

## 24.11.12

* Improvements to 'update' command handling.
* Added 'update diff' command.

## 24.11.8

* Added 'update' command

## 24.11.7

* Added support for positional args ($1, $2) within the .myCommand values
* Always load the .myCommand file in the user home directory (even if not in current directory tree)

## 24.10.16

* BugFix: Replacing variables in array when merging causes order issues

## 24.10.15.1731

* Added code to preserve command order
* Partial command match no longer supported
* BugFix: Infinite loops possible by variable dereferencing

## 24.10.15.1457

* Unknown variable references are passed on to eval

## 24.10.15

* BugFix: Commands containing \n not processed correctly

## 24.10.14

* Added support to combine all .myCommand files in the directory tree
* Added support for INI section grouping
* Changed 'add' command to 'set'

## 24.10.10

* Added support for surrounding variables with '{}'

## 24.10.9.1616

* Fix to preserve quotes around arguments when passing

## 24.10.9

* Added 'list' command

## 24.10.7.1312

* Changed to using file ".myCommand" as default

## 24.10.7.1216

* Added ability to define variables within the .myVersion file that can be referenced and expanded in the key values

## 24.10.7

* Initial Creation
