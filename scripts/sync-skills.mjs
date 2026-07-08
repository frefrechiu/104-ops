#!/usr/bin/env node
// Mirrors .claude/skills/104-ops and .claude/skills/104-archetype into the
// per-CLI skill directories other tools expect, so the repo works the same
// way across CLIs without hand-duplicating SKILL.md content.
//
// .claude/skills/* is the ONLY place to edit these skills. Run this script
// after any change, before committing — CI fails the build if a mirror ever
// drifts from the source (see .github/workflows/ci.yml).
//
// Usage: node scripts/sync-skills.mjs

import { readdir, mkdir, copyFile, rm, stat } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const REPO_ROOT = dirname(dirname(fileURLToPath(import.meta.url)));
const SOURCE_DIR = join(REPO_ROOT, ".claude", "skills");
const SKILLS = ["104-ops", "104-archetype"];
const MIRROR_ROOTS = [".agents", ".grok", ".kimi", ".opencode", ".qwen", ".antigravitycli"];

// Never mirror a user's real resume/CV or Python build artifacts, even if
// they happen to exist locally at sync time.
const EXCLUDE_NAMES = new Set(["resume.md", "cv.md", "__pycache__"]);
const EXCLUDE_EXTENSIONS = new Set([".pyc"]);

function shouldExclude(name) {
  if (EXCLUDE_NAMES.has(name)) return true;
  const dot = name.lastIndexOf(".");
  if (dot !== -1 && EXCLUDE_EXTENSIONS.has(name.slice(dot))) return true;
  return false;
}

async function copyTree(srcDir, destDir) {
  await mkdir(destDir, { recursive: true });
  const entries = await readdir(srcDir, { withFileTypes: true });
  for (const entry of entries) {
    if (shouldExclude(entry.name)) continue;
    const srcPath = join(srcDir, entry.name);
    const destPath = join(destDir, entry.name);
    if (entry.isDirectory()) {
      await copyTree(srcPath, destPath);
    } else if (entry.isFile()) {
      await copyFile(srcPath, destPath);
    }
  }
}

async function main() {
  for (const mirrorRoot of MIRROR_ROOTS) {
    for (const skill of SKILLS) {
      const dest = join(REPO_ROOT, mirrorRoot, "skills", skill);
      // Clean rebuild so a file removed from the source doesn't linger in a mirror.
      await rm(dest, { recursive: true, force: true });
      const src = join(SOURCE_DIR, skill);
      if (
        !(await stat(src)
          .then(() => true)
          .catch(() => false))
      ) {
        throw new Error(`Source skill directory missing: ${src}`);
      }
      await copyTree(src, dest);
      console.log(`synced ${mirrorRoot}/skills/${skill}`);
    }
  }
  console.log("\nAll mirrors synced from .claude/skills/*.");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
