const fs = require('fs');
const path = require('path');

function walk(dir, callback) {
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
walk('./src', (file) => {
  let content = fs.readFileSync(file, 'utf8');
  const original = content;
  
  // Fix 'import type * as React from "react"' -> 'import * as React from "react"'
  content = content.replace(/import type \* as React from 'react';/g, "import * as React from 'react';");
  content = content.replace(/import type \* as React from "react";/g, 'import * as React from "react";');
  
  // Fix 'import React from "react"' -> 'import * as React from "react"'
  content = content.replace(/^import React from 'react';$/m, "import * as React from 'react';");
  content = content.replace(/^import React from "react";$/m, 'import * as React from "react";');
  
  if (content !== original) {
    fs.writeFileSync(file, content);
    console.log('Fixed:', file);
    changed++;
  }
});

console.log('Total files changed:', changed);