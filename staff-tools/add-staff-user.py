#!/usr/bin/env python3
"""Make a sign-in line for the staff page.

Easiest: use the Node version, node staff-tools/add-staff-user.mjs luke (works on any Mac).
Or, with a Python that has scrypt:   python3 staff-tools/add-staff-user.py luke
Type the password when asked (nothing shows as you type). It prints one line like
    luke:scrypt$16384$8$1$....$....
Add that line to the STAFF_USERS environment variable in Netlify, with a comma between
people:  josh:scrypt$...,luke:scrypt$...
Only the scrambled hash is stored, never the password. Don't paste these lines into a chat.
To remove someone, delete their part of STAFF_USERS. To make a new session secret:
    python3 staff-tools/add-staff-user.py --secret
"""
import base64
import getpass
import hashlib
import os
import re
import secrets
import sys
import unicodedata

N, R, P = 16384, 8, 1


def b64u(b):
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def make(password):
    if not hasattr(hashlib, "scrypt"):
        raise SystemExit("This Python has no scrypt (the Mac's built-in python3 doesn't). Use the Node version instead:\n"
                         "    node staff-tools/add-staff-user.mjs <name>")
    salt = os.urandom(16)
    key = hashlib.scrypt(unicodedata.normalize("NFC", password).encode("utf-8"), salt=salt, n=N, r=R, p=P, dklen=64, maxmem=64 * 1024 * 1024)
    return "scrypt$%d$%d$%d$%s$%s" % (N, R, P, b64u(salt), b64u(key))


def main():
    args = sys.argv[1:]
    if args == ["--secret"]:
        print(secrets.token_urlsafe(48))
        return
    if len(args) != 1 or not re.fullmatch(r"[a-z0-9._-]{1,32}", args[0].lower()):
        print(__doc__.strip())
        sys.exit(1)
    name = args[0].lower()
    pw = getpass.getpass("Password for %s (12 characters or more): " % name)
    if len(pw) < 12:
        print("Use at least 12 characters. Nothing was made.")
        sys.exit(1)
    if getpass.getpass("Type it again: ") != pw:
        print("Those didn't match. Nothing was made.")
        sys.exit(1)
    print()
    print("%s:%s" % (name, make(pw)))
    print()
    print("Add that line to STAFF_USERS in Netlify (commas between people), then redeploy.")


if __name__ == "__main__":
    main()
