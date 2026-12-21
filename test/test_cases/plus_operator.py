# Test cases for ${VAR:+word} and ${VAR+word} expansion
# Fixtures live in blueprint/projectPlusOperator; each subdirectory defines the variables

def cmd_line(text):
    return "(?m)^CMD: " + text + r"\s*$"

d = "projectPlusOperator/"

test_cases = {
    "plus.user set": {
        "cmd": "plus.user ?", "pwd": d + "set",
        "see": cmd_line(r'echo --user "bob"'),
        "description": ":+ emits word when the variable is set and non-empty",
    },
    "plus.user unset": {
        "cmd": "plus.user ?", "pwd": d + "unset", "pre": "env -u U",
        "see": cmd_line(r'echo'),
        "description": ":+ emits nothing when the variable is undefined",
    },
    "plus.user empty": {
        "cmd": "plus.user ?", "pwd": d + "empty",
        "see": cmd_line(r'echo'),
        "description": ":+ emits nothing when the variable is set but empty",
    },
    "plus.userNoColon set": {
        "cmd": "plus.userNoColon ?", "pwd": d + "set",
        "see": cmd_line(r'echo --user "bob"'),
        "description": "+ emits word when the variable is set",
    },
    "plus.userNoColon empty": {
        "cmd": "plus.userNoColon ?", "pwd": d + "empty",
        "see": cmd_line(r'echo --user ""'),
        "description": "+ emits word when the variable is set but empty",
    },
    "plus.userNoColon unset": {
        "cmd": "plus.userNoColon ?", "pwd": d + "unset", "pre": "env -u U",
        "see": cmd_line(r'echo'),
        "description": "+ emits nothing when the variable is undefined",
    },
    "plus.user from environment": {
        "cmd": "plus.user ?", "pwd": d + "unset", "pre": "U=envuser",
        "see": cmd_line(r'echo --user "\$U"'),
        "description": "The condition variable falls back to the process environment (value left for the shell)",
    },
    "plus.login only username": {
        "cmd": "plus.login ?", "pwd": d + "creds-user",
        "see": cmd_line(r'podman login --username "Jerren-Saunders" repo\.example/img'),
        "description": "Two :+ expressions resolve independently (username only)",
    },
    "plus.login both": {
        "cmd": "plus.login ?", "pwd": d + "creds-both",
        "see": cmd_line(r'podman login --username "Jerren-Saunders" --password "s3cret" repo\.example/img'),
        "description": "Two :+ expressions resolve independently (both defined)",
    },
    "plus.login neither": {
        "cmd": "plus.login ?", "pwd": d + "creds-none",
        "see": cmd_line(r'podman login repo\.example/img'),
        "description": "Two :+ expressions resolve independently (neither defined)",
    },
    "plus.nested set": {
        "cmd": "plus.nested ?", "pwd": d + "set",
        "see": cmd_line(r'echo "a}b x" end'),
        "description": "Word with nested ${OTHER:-x} and a } inside quotes",
    },
    "plus.nested unset": {
        "cmd": "plus.nested ?", "pwd": d + "unset", "pre": "env -u U",
        "see": cmd_line(r'echo end'),
        "description": "Nested word is dropped when the variable is undefined",
    },
    "plus.pos supplied": {
        "cmd": "plus.pos val ?", "pwd": d + "set",
        "see": cmd_line(r'echo --flag val done'),
        "description": "${1:+word} with a positional argument",
    },
    "plus.named supplied": {
        "cmd": "plus.named name=bob ?", "pwd": d + "set",
        "see": cmd_line(r'echo --n bob done'),
        "description": "${name:+word} with a named argument",
    },
    "plus.named missing": {
        "cmd": "plus.named ?", "pwd": d + "unset", "pre": "env -u name",
        "see": cmd_line(r'echo done'),
        "description": "${name:+word} without the named argument",
    },
    "plus.user from user file": {
        "cmd": "plus.user ?", "pwd": d + "userfile",
        "see": cmd_line(r'echo --user "dave"'),
        "description": "Condition variable defined in .myCommands.user",
    },
    "plus.user from IF block": {
        "cmd": "plus.user ?", "pwd": d + "ifblock",
        "see": cmd_line(r'echo --user "erin"'),
        "description": "Condition variable defined in an [IF] block",
    },
    "plus.user via nested reference": {
        "cmd": "plus.user ?", "pwd": d + "indirect",
        "see": cmd_line(r'echo --user "carol"'),
        "description": "Condition variable defined through another variable",
    },
    "plus regress defaults and escapes": {
        "cmd": "plus.regress ?", "pwd": d + "regress",
        "see": cmd_line(r'echo bob bob bob \$WHO'),
        "description": ":-, ${VAR}, $VAR and escaped \\$ are unchanged",
    },
}
