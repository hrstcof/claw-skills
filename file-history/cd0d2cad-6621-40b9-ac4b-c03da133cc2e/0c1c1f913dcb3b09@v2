const { chromium } = require('C:/Users/hrstc/AppData/Roaming/npm/node_modules/@playwright/cli/node_modules/playwright-core');

async function main() {
  const browser = await chromium.connectOverCDP('http://127.0.0.1:9222');
  const contexts = browser.contexts();
  const pages = contexts[0].pages();
  
  console.log('=== All Tabs ===');
  for (let i = 0; i < pages.length; i++) {
    const p = pages[i];
    const text = await p.evaluate(() => document.body.innerText.substring(0, 200));
    console.log(`Tab ${i}: ${p.url()}`);
    console.log(`  Preview: ${text.replace(/\n/g, ' ').substring(0, 120)}`);
    console.log('');
  }

  // Find the tab with page 2 favorites
  let targetTab = null;
  for (const p of pages) {
    if (p.url().includes('favorite_list') || p.url().includes('xiaoheihe')) {
      const text = await p.evaluate(() => document.body.innerText);
      // Check if this is page 2 (contains page-2 specific content)
      if (text.includes('3060') || text.includes('帧生成') || text.includes('长枪')) {
        targetTab = p;
        console.log(`Found Page 2 tab: ${p.url()}`);
        break;
      }
    }
  }

  if (!targetTab) {
    // Fall back: find any xiaoheihe favorites tab
    for (const p of pages) {
      if (p.url().includes('xiaoheihe') && p.url().includes('favorite')) {
        targetTab = p;
        console.log(`Using fallback tab: ${p.url()}`);
        break;
      }
    }
  }

  if (!targetTab) {
    console.log('ERROR: No favorites tab found');
    process.exit(1);
  }

  await targetTab.bringToFront();
  await new Promise(r => setTimeout(r, 1500));

  // Get all post titles on current page
  const titles = await targetTab.evaluate(() => {
    const items = document.querySelectorAll('.post-title');
    return Array.from(items).map(el => el.textContent.trim());
  });
  
  console.log(`\n=== Found ${titles.length} items on current page ===`);
  titles.forEach((t, i) => console.log(`${i+1}. ${t}`));

  // Click each title and capture URL from new tab
  const results = [];
  const initialPageCount = contexts[0].pages().length;

  for (let i = 0; i < titles.length; i++) {
    try {
      // Re-query elements since DOM may change after navigation
      const clicked = await targetTab.evaluate((idx) => {
        const items = document.querySelectorAll('.post-title');
        if (items[idx]) {
          items[idx].click();
          return items[idx].textContent.trim();
        }
        return null;
      }, i);

      if (!clicked) {
        results.push({ title: titles[i], url: '[click failed]' });
        continue;
      }

      // Wait for new page/tab to open
      let newPage = null;
      try {
        newPage = await Promise.race([
          contexts[0].waitForEvent('page', { timeout: 5000 }),
          new Promise(resolve => setTimeout(() => resolve(null), 5000))
        ]);
      } catch(e) {}

      if (newPage) {
        await newPage.waitForLoadState('domcontentloaded', { timeout: 8000 }).catch(() => {});
        const url = newPage.url();
        results.push({ title: clicked, url: url });
        console.log(`${i+1}. ${clicked} -> ${url}`);
        
        // Close the new tab
        await newPage.close().catch(() => {});
        await new Promise(r => setTimeout(r, 500));
      } else {
        // Check if navigated in same tab or no response
        results.push({ title: clicked, url: '[no new tab - check if nav in same page]' });
        console.log(`${i+1}. ${clicked} -> [no new tab opened]`);
      }
      
      // Go back to favorites list if needed
      await targetTab.bringToFront();
      await new Promise(r => setTimeout(r, 300));
      
    } catch(e) {
      results.push({ title: titles[i], url: `[error: ${e.message}]` });
      console.error(`Error on item ${i+1}: ${e.message}`);
    }
  }

  console.log('\n=== FINAL RESULTS ===');
  results.forEach((r, i) => {
    console.log(`${i+1}|${r.title}|${r.url}`);
  });
}

main().catch(e => { console.error(e.message); process.exit(1); });
