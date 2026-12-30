#!/usr/bin/env python3
"""Replace pershoot KernelSU-Next's stock manager keys with Wild_KSU's.

Wild_KSU keeps the manager size/hash in kernel/Kbuild as
KSU_NEXT_MANAGER_SIZE / KSU_NEXT_MANAGER_HASH. pershoot's dev-susfs fork
instead parses a comma-separated KSU_NEXT_MANAGER_LIST with its own stock
KSUN/pershoot entries. Replace that list outright with Wild_KSU's single
entry so no stock key stays trusted.
"""

import re
import sys

SIZE_RE = re.compile(
    r"^[ \t]*KSU_NEXT_MANAGER_SIZE[ \t]*:?=[ \t]*(\S+)[ \t]*$", re.M
)
HASH_RE = re.compile(
    r"^[ \t]*KSU_NEXT_MANAGER_HASH[ \t]*:?=[ \t]*(\S+)[ \t]*$", re.M
)


def exactly_one(text, pattern, what):
    matches = pattern.findall(text)
    if len(matches) != 1:
        sys.exit(f"ERROR: {what} matched {len(matches)} time(s), expected 1")
    return matches[0]


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: apply_wildksu_manager.py <wild_kbuild> <root_kbuild>")

    wild_path, root_path = sys.argv[1], sys.argv[2]
    wild = open(wild_path, encoding="utf-8").read()
    size = exactly_one(wild, SIZE_RE, f"Wild_KSU manager size in {wild_path}")
    digest = exactly_one(wild, HASH_RE, f"Wild_KSU manager hash in {wild_path}")

    if not re.fullmatch(r"0x[0-9a-fA-F]+", size):
        sys.exit(f"ERROR: Wild_KSU manager size is not a hex value: {size!r}")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
        sys.exit(f"ERROR: Wild_KSU manager hash is not 64 hex chars: {digest!r}")

    root = open(root_path, encoding="utf-8").read()
    entry = f"{size}:{digest}"
    replacement = (
        f"ifndef KSU_NEXT_MANAGER_LIST\n"
        f"# Wild_KSU manager signature (TheWildJames/Wild_KSU kernel/Kbuild)\n"
        f"KSU_NEXT_MANAGER_LIST := {entry}\n"
        f"endif\n"
    )

    blocks = re.findall(
        r"(?ms)^ifndef[ \t]+KSU_NEXT_MANAGER_LIST[ \t]*\n.*?^endif[ \t]*\n?",
        root,
    )
    if len(blocks) == 1:
        root = root.replace(blocks[0], replacement, 1)
    else:
        direct = re.findall(
            r"(?ms)^KSU_NEXT_MANAGER_LIST[ \t]*:=[^\n]*\n", root
        )
        if len(direct) != 1:
            sys.exit(
                "ERROR: could not find exactly one KSU_NEXT_MANAGER_LIST "
                f"definition in {root_path}"
            )
        root = root.replace(direct[0], replacement, 1)

    lists = re.findall(
        r"(?m)^[ \t]*KSU_NEXT_MANAGER_LIST[ \t]*:?=[ \t]*(\S+)[ \t]*$", root
    )
    if lists != [entry]:
        sys.exit(
            f"ERROR: expected only KSU_NEXT_MANAGER_LIST := {entry}, "
            f"found {lists!r}"
        )

    open(root_path, "w", encoding="utf-8").write(root)
    print(
        "Wild_KSU manager signature applied to pershoot KernelSU-Next: "
        f"size={size} sha256={digest}"
    )


if __name__ == "__main__":
    main()
