#!/bin/bash
# Download every raw simulation file this project uses into one fresh folder, and record
# where each came from, when, and its SHA-256 (data provenance).
#
#   bash download_data_alexis.sh            -> ~/CATS_fresh
#   bash download_data_alexis.sh <folder>   -> <folder>
#   ALL_AREPO=1 bash download_data_alexis.sh   also the two AREPO runs not yet analysed
#
# Safe to run again: finished files are skipped, a cut-off file is resumed.
# Writes <folder>/download_manifest_alexis.tsv: file, url, download time (UTC), bytes, sha256.

set -u
DEST="${1:-$HOME/CATS_fresh}"
BASE="https://users.flatironinstitute.org/~bburkhart/data/CATS"
MANIFEST="$DEST/download_manifest_alexis.tsv"
mkdir -p "$DEST"
[ -f "$MANIFEST" ] || printf 'file\turl\tdownloaded_utc\tbytes\tsha256\n' > "$MANIFEST"

FAILED=0

get() {   # get <url> <path relative to DEST>
  url="$1"; rel="$2"; out="$DEST/$rel"
  mkdir -p "$(dirname "$out")"
  if grep -q "^$rel	" "$MANIFEST"; then
    echo "already done: $rel"
    return 0
  fi
  echo ""
  echo "downloading: $rel"
  if curl -fL --retry 5 --retry-delay 10 -C - -o "$out" "$url"; then
    when="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    bytes="$(wc -c < "$out" | tr -d ' ')"
    sha="$(shasum -a 256 "$out" | cut -d' ' -f1)"
    printf '%s\t%s\t%s\t%s\t%s\n' "$rel" "$url" "$when" "$bytes" "$sha" >> "$MANIFEST"
    echo "ok: $rel  sha256 $sha"
  else
    echo "FAILED: $url"
    FAILED=$((FAILED + 1))
  fi
}

# --- CATS Cho-ENO, Stage A: the four runs, primary snapshot, density and B field ---------
for run_snap in b1p1:900 b1p.01:900 b.1p1:900 b.1p.01:750; do
  run="${run_snap%%:*}"; snap="${run_snap##*:}"
  for comp in dens magx magy magz; do
    stem="${comp}_t${snap}"
    url="$BASE/MHD/256/$run/t_$snap/$stem"
    # most cubes are gzipped; the b.1p.01 density is stored uncompressed (BUG_LOG.md, bug 1)
    if [ "$run" = "b.1p.01" ] && [ "$comp" = "dens" ]; then
      get "$url.fits" "$run/$stem.fits"
    else
      get "$url.fits.gz" "$run/$stem.fits.gz"
    fi
  done
done

# --- CATS AREPO, Stage B: gravity off (snap_000) and on ----------------------------------
AREPO="mhd256GB100M10:156 mhd256GB30M10:073"
if [ "${ALL_AREPO:-0}" = "1" ]; then
  AREPO="$AREPO mhd256GB10M10:066 mhd256GB1M10:051"
fi
for run_snap in $AREPO; do
  run="${run_snap%%:*}"; on="${run_snap##*:}"
  for snap in 000 "$on"; do
    get "$BASE/arepo/$run/snap_$snap.hdf5" "arepo/$run/snap_$snap.hdf5"
  done
done

echo ""
echo "Manifest: $MANIFEST"
cut -f1,3,5 "$MANIFEST"
if [ "$FAILED" -gt 0 ]; then
  echo ""
  echo "$FAILED file(s) FAILED. Run the same command again to retry them."
  exit 1
fi
echo ""
echo "All files downloaded."
