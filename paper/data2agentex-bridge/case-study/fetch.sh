#!/bin/sh
# Download what the checks read. Run in an empty folder that holds these scripts.
# Needs the Kaggle CLI, signed in as the submitter. No token is stored here.
set -e
mkdir -p sub56568083 pkg56568083 fam/56555905/x replay113579891 more
kaggle competitions submission-download 56568083 -p sub56568083
unzip -q -o sub56568083/56568083.raw -d pkg56568083
kaggle competitions submission-download 56555905 -p fam/56555905
unzip -q -o fam/56555905/56555905.raw -d fam/56555905/x
while read id seat; do
  if [ "$id" = 113579891 ]; then dir=replay113579891; else dir=more/$id; fi
  mkdir -p "$dir"; kaggle competitions replay "$id" -p "$dir"
done < episodes.txt
