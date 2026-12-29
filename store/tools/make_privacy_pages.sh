#!/bin/sh
# Fills the placeholders of the privacy policy (Task 25, 2026-12-29).
# The templates stay in Git without contact data; the result goes to
# build/site/ (ignored by Git), ready to upload to the website repository.
# From the repository root in Git Bash:
#   sh store/tools/make_privacy_pages.sh "<developer name>" <public contact address> "<date EN>" "<date ES>"
set -e
[ $# -eq 4 ] || { echo "4 values needed: see the comment in this file"; exit 1; }
mkdir -p build/site
for f in nimortal-privacy nimortal-privacy-es; do
	[ $f = nimortal-privacy ] && date=$3 || date=$4
	sed "s/\[DEVELOPER_NAME\]/$1/g; s/\[CONTACT_EMAIL\]/$2/g; s/\[EFFECTIVE_DATE\]/$date/g" store/privacy/$f.html > build/site/$f.html
done
! grep -nE '\[[A-Z_]+\]' build/site/*.html
