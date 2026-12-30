# OwnFonts: website and command line (ownfonts-cli) in one image.
#
#   docker build -t ownfonts .
#
# How to run it: see "Docker" in README.md.

# ---- Builds the site (Hugo) and installs the server's npm dependencies
FROM debian:trixie-slim AS build

ARG HUGO_VERSION=0.145.0
ARG HUGO_SHA256_amd64=f734be717676acdc4f59d7c348e5e45188778f8c4a14022e102b4c3216971658
ARG HUGO_SHA256_arm64=4b7717d9c65ab0ae17a8b31c2a4e7aa731cfd5326075eeae106d47942bddbf7a

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl git golang-go nodejs npm rsync \
 && arch="$(dpkg --print-architecture)" \
 && case "$arch" in \
      amd64) sha="$HUGO_SHA256_amd64" ;; \
      arm64) sha="$HUGO_SHA256_arm64" ;; \
      *) echo "Unsupported architecture: $arch" >&2; exit 1 ;; \
    esac \
 && curl -fsSL -o /tmp/hugo.deb "https://github.com/gohugoio/hugo/releases/download/v${HUGO_VERSION}/hugo_extended_${HUGO_VERSION}_linux-${arch}.deb" \
 && echo "$sha  /tmp/hugo.deb" | sha256sum -c - \
 && apt-get install -y /tmp/hugo.deb \
 && rm -rf /tmp/hugo.deb /var/lib/apt/lists/*

WORKDIR /src
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
# APP_USER=root: build-site.sh switches user with sudo otherwise. It also leaves
# public/ readable only by root, and the server runs as another user
RUN APP_USER=root CACHE_DIR=/tmp/site-cache scripts/build-site.sh \
 && npm prune --omit=dev --no-audit --no-fund \
 && rm -rf resources \
 && chmod 755 public

# ---- Runtime
FROM debian:trixie-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl fontforge-nox imagemagick nodejs poppler-utils potrace \
      python3 python3-brotli python3-fontforge python3-fonttools python3-numpy \
      python3-opencv python3-scipy uuid-runtime \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --uid 1000 --create-home ownfonts

WORKDIR /opt/ownfonts
COPY --from=build /src ./
# The code belongs to root; the server only writes to these folders
RUN install -d -o ownfonts -g ownfonts /data public/fonts uploads \
 && ln -s /opt/ownfonts/ownfonts/ownfonts-cli /usr/local/bin/ownfonts-cli

ENV NODE_ENV=production HOST=0.0.0.0 PORT=3000 DATA_DIR=/data PYTHONDONTWRITEBYTECODE=1
USER ownfonts
EXPOSE 3000
# /data: accounts, private fonts and editor data. public/fonts: generated fonts
VOLUME ["/data", "/opt/ownfonts/public/fonts"]
ENTRYPOINT ["/opt/ownfonts/docker/entrypoint.sh"]
CMD ["node", "server.js"]
