<!-- markdownlint-configure-file {
    "no-inline-html": {
        "allowed_elements": [ "div", "img" ]
    },
    "no-multiple-blanks": {
        "maximum": 4
    }
}
-->
<!-- spell-checker:ignore MyCE sdiff kshrc pushd shopt -->
# My Command Engine (MyCE)

**Ditch outdated global aliases: hierarchical, context-aware project commands in pure Bash—no dependencies, no global pollution!**

<!-- <div align="center"><img src="./logo/MyCEv2.png" alt="MyCE Logo"></div> -->
<div align="center"><img src="./logo/MyCEv2.png" alt="MyCE Logo"></div>

## Overview

My Command Engine or MyCE (as in "Mice") is a powerful, context-aware command-line tool, written intirely in bash, and designed to streamline project workflows by utilizing custom command definitions stored in `.myCommands` files within the directory tree.
It searches for `.myCommands` files from the root down to the current directory, merging commands to create a localized and context-sensitive command set.
The `$HOME/.myCommands` file will always be processed first, even if not executed within your $HOME directory.
This tool is ideal for developers who frequently switch between projects or environments and need specific commands scoped to each context.

```ini
[server]
start="docker-compose up"
stop="docker-compose down"
```

Running `my server.start` will execute docker-compose up.


## Features

- **Context-Aware Commands**: Executes commands based on the `.myCommands` file located in the current directory or its parent directories.
- **Scoped Command Aliases**: Each directory (or project) can define its own command aliases without impacting other directories.
- **Ease of Use**: A simple command `my <key>` is all you need to invoke the corresponding full command defined in the `.myCommands` file.
- **Recursive Lookup**: If a `.myCommands` file is not found in the current directory, the script searches parent directories until one is found.
- **Merged Configurations**: Reads `.myCommands` files from the root directory down to the present working directory, merging them to build a complete command set. If duplicates are found, the command closest to the current directory takes precedence.
- **Sectioned Commands**: Uses INI-style sections in `.myCommands` files to organize and access commands with dot-delimited syntax. This allows grouping related commands for better clarity and organization:
- **Positional Args**: Values within the `.myCommands` file can use positional argument references (ie $1, $2, ${3}), reference all arguments with $@ or $*, or reference remaining (non-referenced) arguments with $@+ or $*+.
- **Nested Command Invocation**: Command values can call another MyCE key inline using `${key args...}` for cleaner alias composition without explicitly calling `my`.
- **Named Parameters**: Commands can accept named parameters using `key=value` or `key:value` syntax, referenced with `$name` or `${name:-default}` patterns for cleaner, more maintainable command definitions.
- **Default Variable Values**: Default values for variables may be set using the following syntax: `${1:-defaultValue}` or `${CONST:-defaultValue}`
- **Conditional Words**: `${VAR:+word}` expands to `word` only when `VAR` is set and non-empty (`${VAR+word}` when it is set at all), otherwise to nothing. It works with variables, positional arguments and named parameters, e.g. `${1:+--flag $1}`.
- **Argument Passing**: Additional arguments provided after the command alias are passed directly to the underlying command. This enables dynamic behavior and flexible command usage.
- **Fallback to Shell**: If the requested alias is not found in the merged `.myCommands` configurations, the script will pass the command to the shell, allowing standard shell commands to work seamlessly with `my`.
- **Cross-Domain Commands with Variables**: Commands can reference variables set in different `.myCommands` files, allowing for reusable, high-level command configurations across directories. This feature is useful for defining generic commands in higher-level folders and reusing them in specific contexts within the workspace.
- **Conditional Variable Definitions**: Use `[IF]...[ELSE IF]...[ELSE]...[FI]` blocks to conditionally define variables based on conditions.
This allows environment-specific configurations, tool selection, and feature flags—all from a single `.myCommands` file.
Conditionals are evaluated after all files are loaded, so child-directory variable overrides affect parent-directory conditionals.
- **Include Files**: Other files can be included for re-use and/or keeping secret credentials in separate files


## Installation

1. **Download the File**:
    Ensure the script file (`my`) is placed in a directory that is included in your system's $PATH.
    It is recommended to install at `/usr/local/bin/my`
    The permissions of the downloaded file will also need to be updated to allow for execution

    ```shell
    # Note: You may need to run with `sudo`
    curl -o /usr/local/sbin/my https://raw.githubusercontent.com/jerrens/MyCE/refs/heads/main/my
    chmod a+rx /usr/local/sbin/my
    ```

### Installing the MyCE Agent Skill

The repository includes a MyCE skill for coding agents at `.agents/skills/myce/SKILL.md`.
It explains how MyCE resolves hierarchical `.myCommands` aliases, how to discover and preview definitions, and how to use aliases safely without assuming that `my` runs commands in a container.

To install the skill in your user-level agent skills directory, run this from the repository root:

```bash
mkdir -p ~/.agents/skills/myce/
cp .agents/skills/myce/SKILL.md ~/.agents/skills/myce/
```

After MyCE is installed, run `my update agent-skill` to install or update the skill. The command uses the skill file from the current repository or alongside the `my` script when available; otherwise it downloads the latest version from GitHub.

This copies the skill to `~/.agents/skills/myce/SKILL.md`, making it available to agents that load user-level skills. This is separate from installing the MyCE `my` command-line script.


1. **Create `.myCommands` files**:
    Add a `.myCommands` file in the root directories of your projects.

    A sample is available at <https://github.com/jerrens/MyCE/blob/main/.myCommands.example>

> [!TIP]
> For enhanced usability, consider enabling TAB command completion. See the [Enable TAB Command Completion](#enable-tab-command-completion) section below.

**Optional**: You can add `my` to your `.bashrc` or `.zshrc` if you prefer:

```bash
alias my='/path/to/my'
```

## Technical Documentation

For in-depth information about advanced bash syntax handling and comprehensive examples of complex command definitions, see:

- **[Bash Syntax Support](./documentation/BashSyntaxSupport.md)** - Guide covering how MyCE handles command substitution `$(...)`, backticks, quotes, process substitution, escaped spaces, and parameter expansion with practical examples.

## Usage

### Basic Structure of `.myCommands` File

The `.myCommands` files uses INI-style sections to allow optional grouping, and key-value pairs where each key is an alias for a command, and the value is the corresponding command.

### Constants

Keys that are to be used internally to store reusable values in other commands (not commands to be executed) can be defined using all capital letters and the underscore character (`[A-Z_]`).
Keys that are fully uppercase are:

- Ignored by default by the `list` command (use `-a` flag to view)
- Cannot not be executed directly (ie. `my CONST`)
- Can be referenced in other commands using the following syntax: `build=pushd "$WORKSPACE_ROOT" && ...`

If you wish to view the evaluated value of a constant, you can use the dry-run flag (ie. `my -d CONST`).
Constants are also included in the output of the `definition` location action.

> [!NOTE]
> **Legacy File Name Support**: MyCE originally used `.myCommand` as the file name.
> For backward compatibility, the script still supports this legacy name, though `.myCommands` (plural) is now the standard and recommended filename.

#### Importing other files

Other files may be included by using the `include <FILE>` syntax.
The path may be absolute or relative and should follow the same INI-style syntax.
If you want to include `.myCommands` in source control, it is recommended that you take advantage of this feature to store your credentials in a separate file.


#### Local Variants

By default, `.myCommands` files with a `.<suffix>` will automatically be parsed (ie. `.myCommands.local`, `.myCommands.user`).
Only the `local` and `user` suffixes are loaded by default; set `MY_ALLOW_SUFFIXES` (space or comma separated, ie. `MY_ALLOW_SUFFIXES="private,work"`) to load others. All other suffixes (`.example`, `.bak`, etc.) are ignored.
Any file (including the base file) whose first line is a comment containing `my:ignore` (ie. `# my:ignore`, `; my:ignore`, `// my:ignore`) is skipped.
These variants with a suffix are processed so that they will override or append any existing definitions in the `.myCommands` file.
This is helpful if the `.myCommands` file is included in a repo, but you need to override the default repo value with a custom variant that applies for your repo, but that doesn't apply for others on the team.
In is recommended you add the following line to your `.gitignore` repo file: `**/.myCommands.*`.

#### Multi-line Commands

Values may span multiple lines by ending the line with a `\` char or using the `'''` or `"""` heredoc style.
Note: Whitespace is only preserved when using the `'''` syntax.

#### Optional Descriptions

Command aliases can be documented with optional descriptions by placing a `# description:` comment immediately before the command definition.
Descriptions are included in the output of dry-run previews (`?` or `-d` option), the `definition` action, and the `list` action with the `-d` flag.

```ini
[tools]
# description: Get the current date and time
now=date +%T

[docker]
# description: List running containers
ps=docker ps -a --format "table {{.ID}}\t{{.Image}}\t{{.Status}}"

# Commands without descriptions are also supported
clean=docker system prune -f
```

When using `my tools.now ?`, the output will show the description along with the command:

```text
SRC: /home/user/.myCommands:42
DESC: Get the current date and time
CMD: date +%T
```

Use `my definition tools.now` to see which files define the command and their descriptions:

```text
/home/user/.myCommands:42 [tools]⇒ now   Get the current date and time
/home/user/project/.myCommands:8 [tools]⇒ now   Get the project-specific time format
```

Use `my list -d` to view commands with their descriptions in a two-column format:

```shell
>$ my list -d tools
docker.clean      
docker.ps         List running containers
tools.now         Get the current date and time
```

#### Positional Argument Expansion

Commands support multiple ways to reference arguments:

- `$1`, `$2`, `${3}` - Access specific numbered arguments
- `$@` - Expands to all arguments as separate quoted strings (useful for preserving argument boundaries)
- `$*` - Expands to all arguments as a single unquoted string
- `$@+`, `$*+` - Expands to remaining (non-referenced) arguments only—useful when you reference specific positions but want to pass unconsumed args through

Runtime arguments are treated as data when expanded into a command definition: shell syntax inside an argument, such as `$(...)` or `;`, is not executed. Command definitions themselves remain shell code, so only use `.myCommands` files you trust.
Argument references are expanded by MyCE even inside single quotes, so the target program still receives its single-quoted text with the value in place. Escape a reference as `\$` to pass it through unchanged for the target program (for example, an inner shell or `awk`):

```ini
; `my show "a b"` prints <a b>
show=printf '<%s>\n' '${1}'
; awk receives '{print $1}'
column=awk '{print \$1}'
```

When the single-quoted text is a script (`sh -c`, `bash -c`), an expanded value becomes part of that script and can run as code. Pass the value after the script as a positional argument instead, and escape the inner shell's reference:

```ini
process=sh -c 'printf "%s\n" "\$1"' _ "${1}"
```

##### Basic Positional Arguments

Example:

```ini
[tools]
# Using specific positional arguments
greet=echo "Hello $1, welcome $2"

# Using $@ to pass all arguments as separate items
run_all=echo "Running with $@"

# Using $* to pass all arguments as a single string
combine=echo "Combined: $*"
```

```bash
>$ my tools.greet Alice bob
Hello Alice, welcome bob

>$ my tools.run_all file1 file2 file3
Running with file1 file2 file3

>$ my tools.combine one two three
Combined: one two three
```

##### Remaining Arguments (`$@+` and `$*+`)

When your command references specific positional arguments, you can use `$@+` or `$*+` to include all arguments that weren't explicitly referenced.
This is useful for building flexible commands that extract certain args for specific purposes while forwarding the rest unchanged.

**How it works:**

- If a command references `$1` and `$3`, then `$@+` expands to arguments 2 and 4+ (all args except those at positions 1 and 3)
- `$@+` expands remaining args as separate items (preserves word boundaries)
- `$*+` expands remaining args as a single unquoted string

Example:

```ini
[build]
# Compile: use source file ($1) and output file ($3), forward remaining compiler flags
compile=gcc -c $1 -o $3 $@+
```

```bash
>$ my build.compile main.c -O2 program.o -Wall -Wextra
gcc -c main.c -o program.o -O2 -Wall -Wextra
```

In this example:

- `$1` (main.c) = source file
- `$2` (-O2) = not explicitly referenced, included in `$@+`
- `$3` (program.o) = output file
- `$@+` = remaining args (the unreferenced -O2 and any additional flags like -Wall -Wextra)

Another example with simple forwarding:

```ini
[docker]
# Reference the container name, forward all other docker run options
run=docker run --name $1 $@+
```

```bash
>$ my docker.run myapp -it -e DEBUG=1 --volume /data:/data alpine
docker run --name myapp -it -e DEBUG=1 --volume /data:/data alpine
```

#### Named Parameters

In addition to positional arguments, commands can use named parameters passed from the command line.
This provides a more readable and maintainable alternative to positional arguments when you have multiple optional arguments.

Named parameters use `key=value` or `key:value` syntax on the command line and are referenced in command definitions using `$name` or `${name}` syntax.

**How it works:**

- Named parameters are extracted from the command line before positional argument processing
- Both `=` and `:` delimiters are supported: `name=John` or `name:John`
- Values can be quoted to include spaces: `name="John Doe"` or `name='John Doe'`
- References to named parameters support default values: `${name:-Guest}`
- Named parameters that aren't referenced in the command are passed through unchanged to the underlying command
- Positional arguments (`$1`, `$2`, etc.) and named parameters can be used together in the same command

**Basic Example:**

```ini
[user]
# Define command using named parameters
greet=echo "Hello $first $last, welcome to $location"
```

```bash
>$ my user.greet first=John last=Doe location=Boston
Hello John Doe, welcome to Boston
```

**Named Parameters with Different Delimiters:**

Both `=` and `:` delimiters work interchangeably:

```bash
>$ my user.greet first:Alice last:Smith location:NYC
Hello Alice Smith, welcome to NYC
```

**Named Parameters with Quoted Values:**

Values with spaces must be quoted:

```bash
>$ my user.greet first="John Paul" last="Van Der" location="New York"
Hello John Paul Van Der, welcome to New York
```

**Named Parameters with Default Values:**

Use the `${name:-default}` syntax to provide defaults for parameters that may not be supplied:

```ini
[greet]
welcome=echo "Name: ${name:-Guest}, Status: ${status:-active}"
```

```bash
>$ my greet.welcome name=Alice
Name: Alice, Status: active

>$ my greet.welcome name=Bob status=admin
Name: Bob, Status: admin
```

**Mixed Positional and Named Parameters:**

You can use both positional arguments and named parameters in the same command:

```ini
[file]
# Format: command source_file (positional) with named parameters for options
convert=echo "Converting $1 to $format at $quality quality"
```

```bash
>$ my file.convert input.jpg format=png quality=high
Converting input.jpg to png at high quality
```

#### Nested Command Invocation (`${key args...}`)

You can invoke another MyCE key directly inside a command value by using `${key args...}`.
This allows aliases to be composed without prefixing nested calls with `my`.

**How it works:**

- First token inside `${...}` is treated as the nested command key
- Remaining tokens are treated as positional arguments for that nested command
- Nested references can chain recursively
- Recursion depth is bounded to avoid infinite loops from cyclical references
- If a nested key is not found, the `${...}` expression is preserved and passed through to shell evaluation

Example:

```ini
redir=echo "$1 World"
indir=${redir Hello}
```

```bash
>$ my redir Hello
Hello World

>$ my indir
Hello World
```

> [!NOTE]
> In sectioned configs, nested keys should use their full dotted name.
> Example: use `${alias.redir Hello}` for a key defined as `redir` under `[alias]`.

**Unconsumed Named Parameters Pass-Through:**

If a named parameter isn't referenced in the command definition, it will be passed through to the underlying command:

```ini
[cmd]
# This command doesn't reference 'debug' parameter
run=echo "Running command"
```

```bash
>$ my cmd.run debug=true verbose=true
Running command debug=true verbose=true
```

This allows flexible commands that accept optional parameters not explicitly handled by the command definition.

#### Conditional Variable Definitions

Commands can be conditionally defined based on variable values using `[IF]...[ELSE IF]...[ELSE]...[FI]` blocks.
This allows your `.myCommands` files to adapt to different environments without requiring multiple configuration files.

**When to Use:**

- Environment-specific configurations (dev, staging, production)
- Tool selection based on what's defined in a specific child directory (ie. docker vs podman)
- Feature flags or debug modes
- Parent directory conditionals affected by child directory variable overrides

**Syntax:**

```ini
# Define a variable
CONTAINER_ENGINE=podman

# Conditional block
[IF $CONTAINER_ENGINE == "podman"]
  WEB_CMD=podman run
  EXEC_CMD=podman exec -it
[ELSE IF $CONTAINER_ENGINE == "docker"]
  WEB_CMD=docker run
  EXEC_CMD=docker exec -it
[ELSE]
  WEB_CMD=unknown
  EXEC_CMD=unknown
[FI]

# Use the conditional variable in commands
[ctn]
# description: Run web application
web=${WEB_CMD} my-web-app

# description: Execute command in container
exec=${EXEC_CMD} my-container bash
```

**Supported Operators:**

| Operator | Example | Behavior |
| -------- | ------- | -------- |
| `==` | `[IF $VAR == "value"]` | String equality |
| `!=` | `[IF $VAR != "value"]` | String inequality |
| `matches` | `[IF $VAR matches "pod.*"]` | Regex pattern matching |
| existence (positive) | `[IF $VAR]` | True if variable is non-empty |
| existence (negative) | `[IF !$VAR]` | True if variable is empty or undefined |

**How It Works:**

1. All `.myCommands` files are loaded and parsed (`~/.myCommands` first, then walks from `/` to `$PWD`)
2. Conditionals are stored without evaluating during parsing
3. After all files are loaded, conditionals are evaluated with final variable values
4. In an IF/ELSE IF/ELSE chain, once one condition matches, subsequent blocks are skipped

**Example with Hierarchical Overrides:**

```ini
# File: ~/.myCommands
CONTAINER_ENGINE=podman

[IF $CONTAINER_ENGINE == "podman"]
  MY_EXEC=podman exec -it
[ELSE IF $CONTAINER_ENGINE == "docker"]
  MY_EXEC=docker exec -it
[FI]

[debug]
shell=${MY_EXEC} my-container bash
```

```ini
# File: ~/project/.myCommands
# Override the container engine
CONTAINER_ENGINE=docker
# Now the ELSE IF branch will be used instead of IF
```

Running `my debug.shell` from the `~/project` directory will use `docker exec -it` because the child directory's variable override changes which conditional branch executes.

**Debugging Conditionals:**

Use verbose output to trace condition evaluation:

```bash
# Show which blocks are being evaluated
>$ my -v key

# Show detailed evaluation including condition results
>$ my -vv key 2>&1 | grep "Evaluating block"
```

#### Magic/Built-In Constants

While most variables are not expanded until execution time (after all `.myCommands` files have been processed and merged), there are special variables that are expanded when parsing through `.myCommands` file entries.
These magic constants allow dynamically setting values based on the current details of the `.myCommands` file.

##### `__DIRECTORY__`

References to this magic constant will be replaced with the abolute path of the directory the current `.myCommands` file is stored (ie. `dirname .myCommands`).
This can be used to set a constant (like `WORKSPACE_ROOT`) inside a `.myCommands` file in the root of your project workspace, that can be used in command entries that need to be executed from the workspace root directory regardless of how deep in the workspace directory tree you may be.

#### Example `.myCommands` file

```ini
# Include other files
include credentials.secret

# Variables
LAST_CONTAINER="podman exec -it"
DB_CONTAINER="pod-db"

WORKSPACE_ROOT=__DIRECTORY__

# Commands
echo=echo "Custom Prefix: "
npm="$LAST_CONTAINER npm"

continuation=echo "This is a multi-line command \
that should be treated as a single line command"

heredoc-sq=echo -e '''
"This is a heredoc multiline value.
It will be included in the value with line wraps
    and indentation preserved."
'''

heredoc-dq=echo -e """
"This is a heredoc multiline value.
It will be included in the value with line wraps
    and indentation REMOVED."
"""

deploy=${WORKSPACE_ROOT}/vendor/bin/envoy run deploy

[db]
backup=podman exec --interactive --tty --rm $DB_CONTAINER mongodump
restore=podman exec --interactive --tty --rm $DB_CONTAINER mongorestore
```

### Running the my Script

Create a `.myCommands` file in the root of your project or any directory where you want to define custom commands.
Run the `my` script followed by the *alias* you want to execute, and any additional arguments you may want to pass.
For example, if you're in a directory with the previous `.myCommands` file:

```bash
# Usage:
#    my <alias>

>$ my echo Hello World
Custom Prefix: Hello World

>$ my db.backup --gzip
# Runs: podman exec --interactive --tty --rm pod-db mongodump --gzip
```

## Actions

The `my` script has the following internal commands.
These commands take priority over any keys or aliases of the same name that are defined in any `.myCommands` files, ***so consider them reserved keywords.***

### `help`

Don't worry if you forget the basics.
Simply type `my help` to view the usage details.

```shell
>$ my help

This script will search the current directory tree for a file named '.myCommands', containing
a key that matches the first argument.  If found, the value of that key will be used instead.
This can be used to allow local overriding of certain commands to point to a container
instead of the local installed command.

USAGE:
    my [OPTIONS] [help | version | set | list [-l] [-a] [-d] [-v] [-vv] [PATTERN] | KEY [args...]] [?]

        <KEY> [...args]             The key of the command to run

        list [-l] [-a] [-d] [-v] [PATTERN]    List the available command keys.
                                    Include the '-l' arg to list one key per line.  Default is column view.
                                    Include the '-a' arg to include variables (uppercase)
                                    Include the '-d' arg to show descriptions.  Implies '-l'
                                    Include the '-v' arg to include alias values.
                                    Include the '-vv' arg to recursively expand referenced aliases in values.
                                    Include a PATTERN to filter the results.
                                        Use grep pattern syntax (e.g., \`my list prod\`)

        definition <key>            Identifies the file(s) the given key exist in.

        set <key> <command>         Adds or updates the 'key' to the '${MY_CUSTOM_FILE}' file in the current directory.
                                    The given command will be used whenever called from this level or a descendant.

        update [diff|agent-skill]   Update the script or install/update the agent skill.
                                    If 'diff' is given, then show the changes

        \?                          If the command ends with a '\?' character, then dry-run mode will be enabled.
                                    This is a special syntax for dry-run mode that can be quickly used to check the command.
                                    Then use the UP arrow to recall the previous command and easily remove the dry-run syntax for execution.

        help                        Show usage
        version                     Show version number

    OPTIONS:
        -c      Run the command without sourcing the default shell rc file
        -v      Verbose Level (Multiple may be given to increase the verbosity)
        -d      Dry Run.  A trailing '?' may also be used as a special syntax to enable dry-run mode.
        --no-color
          Disable ANSI color output for this invocation


 By: Jerren Saunders
 Version: 26.11.20
```

### `version`

Not sure if you have the latest version installed?
Run `my version` and compare against the latest version on [GitHub](https://github.com/jerrens/MyCE/releases).


### `set <cmd> <value>`

> [!CAUTION]
> **Experimental!**

This command may be used to add a new value to the `.myCommands` file in the current directory.
The first argument is the key/alias, all remaining arguments will be treated as the value.
If the command should belong inside an INI section, then use a '.' to separate group from the key.
For example:

```bash
my set group.key echo "Hello World"
```

Will be stored as:

```ini
[group]
key=echo "Hello World"
```

### `list [-l] [-a] [-d] [-v] [PATTERN]`

Can't remember what you used as the key?
Just enter `my list` to view the available commands.
If you don't like columns, add the `-l` option at the end to show one command per line.
If you want to view all definitions (including variables), add the `-a` option.
If you want to see descriptions for commands, add the `-d` option to show them alongside the keys.
Note that `-d` automatically enables line-by-line view (implies `-l`).
If you want to include alias values, add the `-v` option.

```shell
>$ my list
The following commands are available:
projA.env.backup                pod.log                         swap.on
projA.env.diff                  pod.ls                          swap.status
projA.env.view                  pod.replace                     test.dblpos1
projB.env.backup                pod.replace+                    test.dblpos2
projB.env.diff                  pod.run                         test.dblpos3
```

To see command descriptions (if they are defined), add the `-d` option:

```shell
>$ my list -d pod
The following commands are available:
pod.con                   Execute an interactive bash shell in container
pod.ls                    List all containers with details
pod.log                   Show the container logs
```

To see alias values, add the `-v` option:

```shell
>$ my list -v pod
The following commands are available:
pod.con                   podman exec --interactive --tty ...
pod.ls                    ${pod.CONTAINER_EXE} ps --all --format "table  {{.Image}}  {{.RunningFor}}  {{.Status}}  {{.Names}}  "
pod.log                   ${pod.CONTAINER_EXE} logs -f
```

Use `-vv` instead of `-v` when you want referenced aliases such as `${pod.CONTAINER_EXE}` to be expanded in the displayed values. The second `v` is specific to the `list` action; global options such as `my -vv list` still control diagnostic verbosity.

MyCE uses ANSI colors in interactive output to distinguish command names, file paths, descriptions, definitions, and referenced variables or aliases. ANSI color is automatically omitted when output is redirected or piped.

If you remember part of the command, add a grep pattern as an option filter the responses

```shell
>$ my list ^projB
The following commands are available:
projB.env.backup                projB.env.diff
```


### `definition <cmd>`

It can be easy to forget which `.myCommands` file you added a definition especially if you're attempting to edit it.
To help locate which file(s) a certain command is defined, you can use the `definition` action to show it's references.

The output will contain the full file path, line number, command reference (section and command), and the value (no substitutions) given in that file.

```shell
 ~/code/MyCE/tests/projectB>$ my definition pod.ls
/home/jerren/.myCommand:91                       [pod]⇒ ls    podman ps --all --format "table  {{.Image}}  {{.RunningFor}}  {{.Status}}  {{.Names}}  "
/home/jerren/code/MyCE/.myCommands:94       [pod]⇒ ls    podman ps --all --format "table  {{.Image}}  {{.RunningFor}}  {{.Status}}  {{.Names}}  "
/home/jerren/code/MyCE/tests/.myCommands:7  [pod]⇒ ls    ${pod.CONTAINER_EXE} ps --all --format "table  {{.Image}}  {{.RunningFor}}  {{.Status}}  {{.Names}}  "
```


### `update [diff|agent-skill] [latest|released|head|main|<TAG>]`

Easily pull down updates from the github repo.
The file will automatically update the MyCE script (typically `/usr/local/bin`) and the permissions set to 755.
This command needs to be run with root level privileges.
If not, it will attempt to elevate itself and prompt for a password if needed.

Use `my update agent-skill` to install or update the MyCE agent skill at `~/.agents/skills/myce/SKILL.md`. It prefers a local repository copy, falling back to the latest version on the main branch when no local copy is available. This updates only the skill and does not require elevated permissions.

If you only want to view the changes (uses `sdiff`) between your local version and the latest version on GitHub, you can use `my update diff`.

You can also reference a version tag with the diff command.
If not specified, the latest released version will be assumed.
If you want to grab the latest version from the `main` branch, specify either `head` or `main`.

You may roll-back to a previously release version by specifying the tag.
Valid tag formats include specific version numbers (e.g., `v26.2.13`), `head` or `main` for the latest development version, and `latest`/`released` for the latest release.
To view all available tags, see [GitHub Repo Tags](https://github.com/jerrens/MyCE/tags).

```shell
my update diff
my update diff head
my update diff v26.2.13

my update head
my update v26.2.13
```


## Options

> [!IMPORTANT]
> Options for the `my` script should be added immediately following the `my` script call (before the key).

### `-v | -vv | -vvv`

Log prints can be enabled for debugging by including the `-v` option.
Crank up the level by stacking more (`-vv`, `-vvv`).
Three levels is currently the most verbosity used in log prints, but if you get a little trigger happy with the `v` key, it will be ok :smiley:.

```shell
my -v build
my -vv build
my -vvv build
```

### `-d`

Curious how your `.myCommands` entries will expand, but not brave enough to just try?
A dry run can be enabled by using the `-d` option.
Note that in dry run mode, output shows three formatted sections:

- **SRC**: The file and line number where the command is defined
- **DESC**: The description (if defined for the command)
- **CMD**: The final expanded command that would be executed

> [!TIP]
> In dry run mode, the expanded command will be printed, but not executed

```shell
>$ my -d pod.con
---- THIS IS A DRYRUN! ----

SRC: /home/user/.myCommands:42
DESC: Execute an interactive bash shell in container
CMD: podman exec -it my-container bash 
```

### `-c`

Include this option if you don't want your shell rc file to expand for this execution.
To always disable sourcing the shell rc file, see [MYCE_RUNCOM](#myce_runcom).

```shell
my -c build
```

### `--no-color`

Disable ANSI color output for a single invocation:

```shell
my --no-color list -d pod
my --no-color pod.con ?
```

To permanently disable ANSI color output for your user account, set `MYCE_NO_ANSI` in your shell startup file:

```shell
export MYCE_NO_ANSI=1
```

This setting applies to list output, dry-run previews, `definition`, and the trailing `@` shorthand. Completion scripts also request no-color output automatically.

### Shorthand Suffixes

#### `?` | `\?` — Dry-Run Preview

A shorthand to preview the command that will be expanded, but not actually run the command, is available by adding a trailing `?` on the command.
When a command that ends with `?` is detected, MyCE will interpret this as a request to print the final command to be executed (and will remove the '?' char).
The output will include the source file location (SRC), any description (DESC) if defined, and the final command (CMD).
This shorthand syntax makes it easy to question the command that will be executed, then if it is the command you want, you can:

> [!IMPORTANT]
> ZSH (including OhMyZSH) has native glob expansion that treats `?` as a single-character wildcard.
> To use the dry-run suffix in ZSH, you must use an escaped `\?` suffix when using this shell: `my alias \?`

1. Press UP-ARROW to recall the previous command from history
1. Press BACKSPACE to remove the '?' char
1. Press ENTER to execute the command

```shell
> my pod.con ?
SRC: /home/user/.myCommands:42
DESC: Execute an interactive bash shell in container
CMD: podman exec -it my-container bash

> my pod.con
root@my-container:/var/www/html#
```

#### `@` — Definition Preview

You can quickly preview where a command is defined by adding a trailing `@` to the command. This acts as a shortcut for the `definition` action, showing the file(s) and line(s) where the command is defined, along with any description.

```shell
> my pod.con @
/home/user/.myCommands:42  pod.con    Execute an interactive bash shell in container
/home/user/project/.myCommands:8  pod.con    Project-specific override (if present)
```

If the command is not found in any `.myCommands` file, you'll see:

```shell
> my unknownkey @
No definition found for 'unknownkey'
```

This makes it easy to locate or verify the source of a command without running it or typing the full `definition` command.


## How it Works - Command Lookup Process

If you're reading this section, welcome fellow nerd :nerd_face:!

1. **Merging and Overriding**:
    The script starts with `~/.myCommands` file if it exists, then moves to the root directory and works down to the current directory (pwd), merging any `.myCommands` files found along the way.
    Any collisions with duplicate keys names will overwrite previous definition values.
    This means that commands defined in `.myCommands` files closer to the current directory override duplicates from higher-level directories.
    This makes the command engine adaptable for different projects, but also allows for globally defined aliases.
    It is important to note that the definitions are not processed during this step, so no variable substitutions will be performed.

2. **Sectioned Access**:
    Commands are referenced using `section.key` syntax if using INI-style sections.

3. **Fallback to Shell**:
    If no matching alias is found, the command is sent to the shell for evaluation.

### Handling Variables Across Directories

Variables can be set in `.myCommands` files at any directory level and accessed by commands in lower directories, allowing for flexible and reusable configurations.
To define a variable, use only uppercase letters, underscores, and dashes (ie `/[A-Z_-]/`).
Variables may be defined inside of a section if desired for better organization of your definitions.
These variables are excluded from the output the `list` subcommand by default unless the `-a` option is specified.

#### Example Hierarchy

```ini
# ~/code/.myCommands
UBUNTU_IMAGE=ubuntu:22.04

[pod]
CONTAINER_EXE=podman

ls=${pod.CONTAINER_EXE} ps --all --format "table  {{.Image}}  {{.RunningFor}}  {{.Status}}  {{.Names}}  "
dist=${pod.CONTAINER_EXE} run -it --rm ${UBUNTU_IMAGE} bash -c "cat /etc/lsb-release | grep DESCRIPTION"
terminal=${pod.CONTAINER_EXE} run -it --rm ${UBUNTU_IMAGE} bash
```

```ini
# ~/code/project_B/.myCommand
UBUNTU_IMAGE=ubuntu:20.04

[pod]
CONTAINER_EXE=docker
```

```bash
~/code/projectA>$ my pod.dist
# CMD: podman run -it --rm ubuntu:22.04 bash -c "grep DESCRIPTION /etc/lsb-release | cut -d'=' -f2"
"Ubuntu 22.04.5 LTS"

~/code/projectB>$ my pod.dist
# CMD: docker run -it --rm ubuntu:20.04 bash -c "grep DESCRIPTION /etc/lsb-release | cut -d'=' -f2"
"Ubuntu 20.04.6 LTS"
# Notice this used docker and Ubuntu 20.04 instead of podman and 22.04

~/code/projectC>$ my pod.dist
# CMD: podman run -it --rm ubuntu:22.04 bash -c "grep DESCRIPTION /etc/lsb-release | cut -d'=' -f2"
"Ubuntu 22.04.5 LTS"
```

### Include Files

Other files may be included by adding a `include <FILE>` line in a `.myCommands` file. The included file can have any name, but its contents must use MyCE configuration syntax.
The key-values defined in the referenced file will be processed as soon as the line is detected.
This means that any definitions in the included file will overwrite any previously defined values and will be overwritten by any values processed later.
Include paths are resolved relative to the file containing the directive unless they are absolute. Paths support a leading `~` and simple environment references such as `$HOME` and `${WORKSPACE}`; paths containing spaces are treated as a single path. Command substitutions, backticks, shell operators, and glob patterns are rejected rather than evaluated. Repeated includes are allowed, but recursive include cycles are skipped with a warning.

This feature is beneficial if you want to keep credentials and secrets in a separate file that is excluded from repositories, but you want the `.myCommands` file to be part of the version history for sharing with other developers.

#### Example Include

```ini
# File: ./.credentials.secret

[secret]
password1=$3cr3+

[toolA]
APIKey=0123456789ABCDEF
```

```ini
# File: ./.myCommands

# Relative paths are supported
# include ./tests/../credentials.secret

# Paths with environment variables are supported
# include $HOME/credentials.secret

# Absolute paths are supported
include ./.credentials.secret


[secret]
localcred=echo 'Password from PWD: "${secret.password1}"'

[toolA]
health=echo curl -s -H "Authorization: Bearer ${toolA.APIKey}" https://api.example.com/status
```

```bash
> my secret.localcred
Password from PWD: "$3cr3+"

> my toolA.health
curl -s -H Authorization: Bearer 0123456789ABCDEF https://api.example.com/status
```

### Organizing Variables in Sections

While variables are typically defined at the top level, they can also be organized within sections for better organization:

```ini
[database]
# Define variables within a section
HOST=localhost
PORT=5432
USER=admin

# Then reference them with dot notation
connect=mysql -h ${database.HOST} -P ${database.PORT} -u ${database.USER}

[cache]
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
```

This approach keeps related variables grouped together and makes them easier to maintain in larger `.myCommands` files.

#### Include File Path Resolution

Include paths are flexible and support several formats:

```ini
# Relative paths (resolved from the directory of the current .myCommands file)
include ./credentials.secret
include tests/../shared.commands

# Absolute paths
include /etc/myCommands/shared

# Paths with environment variable expansion
include $HOME/.myCommands-private
include $WORKSPACE/.myCommands-local
```

This flexibility allows you to organize your command definitions across multiple files while keeping credentials separate from version-controlled `.myCommands` files.

### Advanced List Filtering

The `list` command supports grep-style pattern matching for powerful filtering:

```bash
# Match commands starting with 'pod'
my list ^pod

# Match commands containing 'deploy'
my list deploy

# Match section.command patterns
my list prod\..\*

# Match multiple patterns with alternation
my list "build|test|deploy"
```

You can combine pattern filtering with the formatting options:

```bash
my list -l -d ^docker   # Line-by-line list with descriptions, filtered to commands starting with 'docker'
my list -a -v prod      # Include variables and values for all keys matching 'prod'
```


## Environment Variables

Optional environment variables may be defined to override default values for MyCE.
These variables should be set for the current session by using `export <VARIABLE>=<VALUE>`
or permanently by defining in `.bashrc` or `.zshrc`.

MyCE also recognizes a reserved metadata section named `[MYCE]` in any discovered `.myCommands` file. That section is parsed as configuration metadata only and is not registered as a command namespace. The supported keys mirror the existing environment-variable knobs:

```ini
[MYCE]
NO_ANSI=true
FILE_NAME=.myCommands
COLUMN_WIDTH=120
RUNCOM=~/.bashrc
```

These values are applied as file-sourced defaults. If the equivalent `MYCE_*` environment variable is already present in the process environment, that environment value remains authoritative and overrides the `[MYCE]` file value for the current invocation.

### `MYCE_FILE_NAME`

By default, MyCE will load command definitions from `.myCommands` files in the current directory tree.
Set the value of this variable to the desired file name if you wish to override the file name used.

### `MYCE_COLUMN_WIDTH`

By default, the `list` action will use a column width of 120 when printing aliases.
Set the value of this variable to the desired width, or to `FULL` to use the full terminal width.

### `MYCE_RUNCOM`

By default, MyCE will source the shell's rc file (eg. `~/.bashrc`, `~/.zshrc`, `~/.kshrc`) to the subshell so that user customizations defined there can be used.
Set the value of this variable to an alternative path if the file you want sourced is different from the default shell path (eg. `export MYCE_RUNCOM=~/.profile`).
Set the value of this variable to `false` if you do not want to source any rc file

Related to the `-c` [command line option](#options)

To debug, either view verbose help (`my -vv help`) or search the output of a verbose command execution for the variable name (`my -vvv echo "Hello" | grep "MYCE_RUNCOM"`)

### `MYCE_NO_ANSI`

Set this variable to any non-empty value to permanently disable ANSI color output for your user account. It can be set in `.bashrc` or `.zshrc`:

```shell
export MYCE_NO_ANSI=1
```

Use [`--no-color`](#no-color) when color should be disabled only for one invocation.



## Example Workflow

You have two repositories, Repo1 and Repo2, both with their own `.myCommands` files.

```ini
# Repo1's `.myCommands` file:
build="mvn clean package"
run="java -jar target/app.jar"
```

```ini
# Repo2's `.myCommands` file:

build="npm run build"
run="npm start"
```

When you are working in **Repo1**. To build and run the application:

```bash
my build   # Executes 'mvn clean package'
my run     # Executes 'java -jar target/app.jar'
```

You switch to **Repo2**. Now, running the same my build command:

```bash
my build   # Executes 'npm run build'
my run   # Executes 'npm start'
```

The command executed changes based on the directory you are in, as it reads the `.myCommands` file from that directory.


## Enable TAB Command Completion

### Bash

The bash terminal offers a simple command completion feature using the TAB key while entering commands.
To take advantage of this feature with MyCE, if you already have the folder `/etc/bash_completion.d` you can run `my update` to download the latest release and install the auto-completion script.
You will need to run `exec bash` after the update for your shell to load the new feature.
If you're using a different shell or location for your completion scripts, the manual installation instructions are:

1. Copy the `auto-complete/my.bash` file from this repo to `/etc/bash_completion.d/my.bash_completion`
2. Enable the execute flag (`chmod a+rx`)

This can be done with the following commands (these will likely need to be run as `sudo`)

```bash
curl -o /etc/bash_completion.d/my.bash_completion https://raw.githubusercontent.com/jerrens/MyCE/refs/heads/main/auto-complete/my.bash
chmod a+rx /etc/bash_completion.d/my
```

If you run `exec bash` after doing the above, your environment will be reloaded and you can check to see if the command completion is working by entering `my hel<TAB>`.
If working, it should auto complete to `my help`.
If it does not, you likely need to add one of the following to your `~/.bashrc` file to load the completion script when a session starts.

`source /etc/bash_completion.d/my`

to load the specific file, or to load all files in the `/etc/bash_completion.d` folder, you can add the line:

`for f in /etc/bash_completion.d/*; do source "/etc/bash_completion.d/$f"; done`

After adding one of those lines to `~/.bashrc`, save, then run `exec bash` and try again.

### ZSH / Basic Zsh Setup

If zsh is installed but not your default shell, open a zsh session first with `zsh`, then enable completion in that shell.
The essential requirements for a standard zsh installation are:

1. `compinit` is loaded (`autoload -Uz compinit && compinit`)
2. The completion file is named `_my` and is stored in a directory listed in `$fpath`
3. The completion file is not kept as `_my.zsh` in a random folder

To install MyCE for zsh manually, run the following in a zsh shell:

```zsh
mkdir -p /usr/local/share/zsh/site-functions
sudo install -m 644 auto-complete/_my.zsh /usr/local/share/zsh/site-functions/_my

# Ensure zsh loads completions on startup
if ! grep -q 'autoload -Uz compinit' ~/.zshrc 2>/dev/null; then
  echo 'autoload -Uz compinit && compinit' >> ~/.zshrc
fi
if ! grep -q '/usr/local/share/zsh/site-functions' ~/.zshrc 2>/dev/null; then
  echo 'fpath=(/usr/local/share/zsh/site-functions $fpath)' >> ~/.zshrc
fi

exec zsh
```

If you prefer a custom directory instead of `/usr/local/share/zsh/site-functions`, use this pattern instead:

```zsh
mkdir -p ~/.zsh-completions
cp auto-complete/_my.zsh ~/.zsh-completions/_my
fpath=(~/.zsh-completions $fpath)
autoload -Uz compinit && compinit
```

> [!NOTE]
> The file name must be `_my` (without the `.zsh` suffix) when it is installed in `$fpath`.
> If zsh still does not complete, check `echo $fpath` and confirm the directory containing `_my` is present.

You can also install the completion with the built-in updater when you are already inside zsh:

```zsh
my update
exec zsh
```

If your default shell is bash and you are not using zsh as the login shell, do not run `my update` from bash unless you specifically want bash completion; run it from a zsh session instead.

Once the completion file is in place, test it by entering `my hel<TAB>` inside zsh.
If it works, it should auto-complete to `my help`.

## Guide

If you'd like to learn more about MyCE, an article can be found at <https://medium.com/@jerren/introduction-my-command-engine-myce-42e15028364a> that goes into details and provides some examples.


## Shell Compatibility and Alias Expansion

Testing has been performed in bash and zsh.
MyCE may work in other shells, but some functionality may not work as expected.
If you're using a different shell and something is not working as expected, please report these issues.

### Automatic Shell Detection

MyCE automatically detects your shell (bash, zsh, ksh, etc.) and sources the appropriate runtime configuration file:

- Bash → `~/.bashrc`
- Zsh → `~/.zshrc`  
- Ksh → `~/.kshrc`

This means your shell aliases, functions, and environment variables defined in these files are automatically available to your commands.
You can override this behavior with the `-c` option or by setting the `MYCE_RUNCOM` environment variable.

For Bash specifically, MyCE automatically enables alias expansion when sourcing the rc file, allowing aliases defined in `~/.bashrc` to work in myCommands.

**Note on Aliases:**

If you define aliases in your shell rc file (e.g., `~/.bashrc`, `~/.zshrc`), these are only available in interactive shells by default. In scripts, alias expansion is disabled unless explicitly enabled:

- In Bash, MyCE will attempt to enable alias expansion when sourcing your rc file (using `shopt -s expand_aliases` if available).
- For maximum portability, consider using shell functions instead of aliases for customizations you want available to MyCE.

**Summary:** Alias expansion in scripts is only supported in Bash. In other shells, aliases are not expanded in scripts.


## Troubleshooting

If you find a bug or have a suggestion on a feature to add to MyCE, please open a GitHub Issue, or better yet submit a PR for consideration.

The Discussions page has been enabled on the repo as well. This is a good area to gauge interest in a feature idea with the community and also to share the command keys you’ve come up with for your .myCommands files and help others kick-start their setup.




## License

MIT License
