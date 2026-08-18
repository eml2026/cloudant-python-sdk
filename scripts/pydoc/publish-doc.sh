#!/usr/bin/env bash

set -e

# Store GIT properties in vars
GIT_COMMIT=$(git rev-parse --short HEAD)
GIT_REPO=$(git remote get-url origin)
GH_PAGES_DIR=${GH_PAGES_DIR:-gh-pages}

# Create documentation
printf ">>>>> Generate new documentation\n"
pip install -r requirements-docs.txt
sphinx-build source apidocs -bhtml

printf ">>>>> Publishing pydoc for release build: repo=%s tag=%s\n" "${GIT_REPO}" "${TAG_NAME}"
if [ ! -d "${GH_PAGES_DIR}" ]; then
  printf ">>>>> Cloning repository's gh-pages branch into directory '%s'\n" "${GH_PAGES_DIR}"
  git clone --branch=gh-pages "${GIT_REPO}" "${GH_PAGES_DIR}"
  printf ">>>>> Finished cloning...\n"
fi

pushd "${GH_PAGES_DIR}"

# Remove v prefix from TAG_NAME
TAG_NAME=${TAG_NAME#'v'}

# Semantic version pattern is copied from Semantic Versioning Specification 2.0.0:
# Author: Tom Preston-Werner
# License: Creative Commons ― CC BY 3.0 https://creativecommons.org/licenses/by/3.0/
# Source: https://semver.org/#is-there-a-suggested-regular-expression-regex-to-check-a-semver-string
# Change: Reduced the reg-exp to match only: <major>.<minor>.<patch>
if [[ $TAG_NAME =~ ^(0|[1-9][[:digit:]]*)\.(0|[1-9][[:digit:]]*)\.(0|[1-9][[:digit:]]*)$ ]]; then
# Create a new directory for this tag_name and copy the aggregated pydocs there, if it's a tagged release.
  printf "\n>>>>> Copying aggregated pydocs to new tagged-release directory: %s\n" "${TAG_NAME}"
  rm -rf "docs/${TAG_NAME}"
  mkdir -p "docs/${TAG_NAME}"
  cp -rf ../apidocs/* "docs/${TAG_NAME}"

  printf "\n>>>>> Generating gh-pages index.html...\n"
  ../scripts/pydoc/generate-index-html.sh > index.html

  # Update the 'latest' symlink to point to this directory
  pushd docs
  rm -f latest
  ln -s "./${TAG_NAME}" latest
  printf "\n>>>>> Updated 'docs/latest' symlink:\n"
  ls -l latest
  popd

  printf "\n>>>>> Committing new pydoc...\n"
  git add -f .
  git commit -m "Pydoc for release ${TAG_NAME} (${GIT_COMMIT})"
  git push -f origin gh-pages

  popd

  printf "\n>>>>> Published pydoc for release build: repo=%s tag=%s\n" "${GIT_REPO}" "${TAG_NAME}"
else
  printf "\n>>>>> Failed to publish pydoc for release build: tag_name=%s does not follow Semantic Version pattern\n" "${TAG_NAME}"
  exit 1
fi
