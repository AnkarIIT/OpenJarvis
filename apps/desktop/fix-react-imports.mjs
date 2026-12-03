import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

function walk(dir, callback) {
  if (!fs.existsSync(dir)) {
    console.log('Directory does not exist:', dir);
    return;
  }
  fs.readdirSync(dir).forEach(file => {
    const fullPath = path.join(dir, file);
    if (fs.statSync(fullPath).isDirectory()) {
      walk(fullPath, callback);
    } else if (file.endsWith('.tsx') || file.endsWith('.ts')) {
      callback(fullPath);
    }
  });
}

let changed = 0;
let total = 0;
walk(path.join(__dirname, 'src'), (file) => {
  total++;
  let content = fs.readFileSync(file, 'utf8');
  const original = content;
  
  // Fix 'import type * as React from "react"' -> 'import * as React from "react"'
  // Handle both with and without semicolon
  content = content.replace(/import type \* as React from 'react'/g, "import * as React from 'react'");
  content = content.replace(/import type \* as React from "react"/g, 'import * as React from "react"');
  
  // Fix 'import React from "react"' -> 'import * as React from "react"'
  content = content.replace(/^import React from 'react';?$/m, "import * as React from 'react';");
  content = content.replace(/^import React from "react";?$/m, 'import * as React from "react";');
  
  if (content !== original) {
    fs.writeFileSync(file, content);
    console.log('Fixed:', file);
    changed++;
  }
});

console.log('Total files processed:', total);
console.log('Total files changed:', changed);