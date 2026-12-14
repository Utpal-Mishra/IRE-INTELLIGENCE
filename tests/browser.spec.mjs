import { test, expect } from '@playwright/test';
test('dashboard navigation, filters, calculations and exports',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await expect(page.getByRole('heading',{name:'Ireland at a glance'})).toBeVisible();
 await page.getByRole('button',{name:'Public explorer',exact:true}).click();
 await expect(page.getByRole('heading',{name:'How growth reaches people'})).toBeVisible();
 await expect(page.getByText('€61,666',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Investment',exact:true}).click();
 await page.locator('#case-sector').selectOption('Semiconductors');
 await page.locator('#case-query').fill('Cork');
 await expect(page.locator('#cases')).toContainText('1 selected records');
 const downloaded=page.waitForEvent('download');await page.locator('#case-export').click();expect((await downloaded).suggestedFilename()).toBe('ire-investment-announcements.csv');
 await page.getByRole('button',{name:'Regions & partners',exact:true}).click();
 await page.locator('[data-region="Midlands"]').click();
 await expect(page.locator('#region-detail')).toContainText('Midlands');
 await page.getByRole('button',{name:'Policy',exact:true}).click();
 await page.locator('#policy-query').fill('National Development Plan');
 await expect(page.locator('#policy-list')).toContainText('National Development Plan');
 await page.getByRole('button',{name:'Strategic Transformation Lab',exact:true}).click();
 await expect(page.locator('#scenario-result')).toContainText('3,500');await page.locator('#delivery').fill('101');await expect(page.locator('#scenario-result')).toContainText('within');
 await page.getByRole('button',{name:'Evidence',exact:true}).click();
 await page.locator('#status').selectOption('Committed');await expect(page.locator('#evidence-table')).toContainText('Committed');
 await page.getByRole('button',{name:'Data status',exact:true}).click();await expect(page.getByRole('heading',{name:'Evidence and service status'})).toBeVisible();
});
test('mobile viewport does not cause horizontal page overflow',async({page})=>{
 await page.setViewportSize({width:390,height:844});await page.goto('http://127.0.0.1:8000/');
 for(const name of ['Overview','Public explorer','National development','Investment','Irish startups','Retention & Brexit','Investment Performance','Investment Impact Explorer','Investment Outlook','Investment Allocation Lab','Investor Discovery','Sectors','Regions & partners','Policy','Strategic Transformation Lab','Foresight','Research hub','Evidence','Data status','Service assurance']){
 await page.getByRole('button',{name,exact:true}).click();
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 }
});

test('desktop overview visual and keyboard checks',async({page})=>{await page.setViewportSize({width:1440,height:1000});await page.goto('http://127.0.0.1:8000/');await page.keyboard.press('Tab');await expect(page.locator('.skip')).toBeFocused();await page.keyboard.press('Enter');await expect(page.locator('#main')).toBeFocused();await page.screenshot({path:'test-results/overview-desktop.png',fullPage:true});await page.getByRole('button',{name:'Public explorer',exact:true}).click();await page.screenshot({path:'test-results/public-explorer.png',fullPage:true});});

test('Phase 2 and 3 interactions and source exports',async({page})=>{await page.goto('http://127.0.0.1:8000/');await page.getByRole('button',{name:'National development',exact:true}).click();await expect(page.locator('#la-results')).toContainText('31 authorities');await page.locator('#la-query').fill('Kildare');await expect(page.locator('#la-results')).toContainText('572 completions');await page.getByRole('button',{name:'Foresight',exact:true}).click();await page.locator('#disc').fill('0');await expect(page.locator('#npv-result')).toContainText('Base: €100m');await page.getByRole('button',{name:'Research hub',exact:true}).click();await page.locator('#rel-query').fill('Sartorius');await expect(page.locator('#rel-results')).toContainText('1 relationships');await page.locator('#research-query').fill('Kildare');await expect(page.locator('#research-results')).toContainText('1 matching observations');const dl=page.waitForEvent('download');await page.locator('#research-export').click();expect((await dl).suggestedFilename()).toBe('ire-research.json');});

test('Investment performance, group deduplication and export',async({page})=>{await page.goto('http://127.0.0.1:8000/');await page.getByRole('button',{name:'Investment Performance',exact:true}).click();await expect(page.getByRole('heading',{name:"Capital, returns and Ireland's economic value"})).toBeVisible();await page.locator('#group-select').selectOption('Eli Lilly and Company');await expect(page.locator('#group-summary')).toContainText('USD 2,800m');await page.locator('#group-year').selectOption('2024');await expect(page.locator('#group-summary')).toContainText('USD 1,800m');await expect(page.locator('#group-results')).toContainText('Not disclosed');const dl=page.waitForEvent('download');await page.locator('#group-export').click();expect((await dl).suggestedFilename()).toBe('ire-group-investments.csv');});

test('Service assurance source inventory, filters and correction route',async({page})=>{await page.goto('http://127.0.0.1:8000/');await page.getByRole('button',{name:'Service assurance',exact:true}).click();await expect(page.locator('#audit-results')).toContainText('58 of 58 sources');await page.locator('#audit-query').fill('CSO');await expect(page.locator('#audit-results')).not.toContainText('58 of 58 sources');await expect(page.locator('#audit-results')).toContainText('CSO');const dl=page.waitForEvent('download');await page.locator('#audit-export').click();expect((await dl).suggestedFilename()).toBe('ire-source-review.csv');await expect(page.getByRole('link',{name:'Report evidence or accessibility issue'})).toHaveAttribute('href',/issues\/new\/choose/);});

test('Day 1 outlook and prospect evidence',async({page})=>{await page.goto('http://127.0.0.1:8000/');await page.getByRole('button',{name:'Investment Outlook',exact:true}).click();await expect(page.locator('#outlook-results')).toContainText('1,288 projects');await page.locator('#outlook-horizon').selectOption('10');await expect(page.locator('#outlook-results')).toContainText('2,675 projects');await page.getByRole('button',{name:'Investor Discovery',exact:true}).click();await page.locator('#prospect-status').selectOption('unknown');await expect(page.locator('#prospect-results')).toContainText('6 research records');await page.locator('#prospect-status').selectOption('announced_irish_project');await expect(page.locator('#prospect-results')).toContainText('Form Energy');const dl=page.waitForEvent('download');await page.locator('#prospect-export').click();expect((await dl).suggestedFilename()).toBe('ire-prospect-screening.json');});

 test('Investment lifecycle navigation, year filters, sector timeline, startups, exits and 3-year horizon',async({page})=>{await page.goto('http://127.0.0.1:8000/');await expect(page.getByRole('group',{name:'Analytical journey'})).toBeVisible();await page.locator('#journey-0').click();await expect(page.locator('#group-results')).toBeVisible();await page.getByRole('button',{name:'Investment',exact:true}).click();await page.locator('#case-year').selectOption('2023');await expect(page.locator('#cases')).toContainText('1 selected records');await page.getByRole('button',{name:'Sectors',exact:true}).click();await page.locator('#industry-sector').selectOption('Financial services');await expect(page.locator('#industry-results')).toContainText('Barclays');await page.getByRole('button',{name:'Irish startups',exact:true}).click();await page.locator('#startup-sector').selectOption('Financial services');await expect(page.locator('#startup-results')).toContainText('Blip Payments');await page.getByRole('button',{name:'Retention & Brexit',exact:true}).click();await page.locator('#ret-kind').selectOption('Retail exit / migration');await expect(page.locator('#ret-results')).toContainText('2 documented event records');await expect(page.locator('#ret-results')).toContainText('Unassessed');await page.getByRole('button',{name:'Investment Outlook',exact:true}).click();await page.locator('#outlook-horizon').selectOption('3');await expect(page.locator('#outlook-results')).toContainText('2029');await expect(page.locator('#outlook-results')).not.toContainText('2030');});

test('Sector allocation target, constraints, horizons and export',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await page.getByRole('button',{name:'Investment Outlook',exact:true}).click();
 await expect(page.locator('#alloc-results')).toHaveCount(0);await expect(page.locator('#outlook-results svg')).toHaveCount(2);await page.locator('#outlook-horizon').selectOption('10');await page.locator('#outlook-scenario').selectOption('upside');await page.locator('#go-allocation').click();await expect(page.locator('#alloc-period')).toHaveText('2027–2036');await expect(page.locator('#alloc-baseline')).toHaveValue('upside');await page.locator('#alloc-reset').click();await expect(page.locator('#alloc-results')).toContainText('€13.53bn');
 await page.locator('#alloc-slider').focus();await page.keyboard.press('ArrowRight');await expect(page.locator('#alloc-growth')).toHaveValue('21');
 await page.locator('#alloc-reset').click();
 await page.getByRole('button',{name:'10 years',exact:true}).click();await expect(page.locator('#alloc-period')).toHaveText('2027–2036');
 await page.getByRole('button',{name:'5 years',exact:true}).click();
 await expect(page.locator('.alloc-chart .alloc-sector')).toHaveCount(7);
 await page.screenshot({path:'test-results/investment-allocation-desktop.png',fullPage:true});
 await expect(page.locator('#alloc-results')).toContainText('€13.53bn');
 await expect(page.locator('#alloc-results')).toContainText('2 active sectors');
 await page.getByRole('button',{name:'10 years',exact:true}).click();
 await expect(page.locator('#alloc-results')).toContainText('2036');
 await page.locator('#alloc-growth').fill('200');
 await expect(page.locator('#alloc-results')).toContainText('Target not met');
 await page.locator('#alloc-growth').fill('0');
 await expect(page.locator('#alloc-results')).toContainText('0 active sectors');
 await page.locator('#alloc-growth').fill('-1');
 await expect(page.locator('#alloc-results')).toContainText('valid numeric assumptions');
 await expect(page.locator('#alloc-export')).toBeDisabled();
 await page.locator('#alloc-reset').click();
 await expect(page.locator('#alloc-results')).toContainText('€13.53bn');
 const dl=page.waitForEvent('download');await page.locator('#alloc-export').click();expect((await dl).suggestedFilename()).toBe('ire-sector-allocation.json');
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();await page.screenshot({path:'test-results/sector-allocation-mobile.png',fullPage:true});
});

test('Annual investment impact explorer, filters, gaps and CSV',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await page.getByRole('button',{name:'Investment Impact Explorer',exact:true}).click();
 await expect(page.locator('#impact-result')).toContainText('2017 = 100');
 await expect(page.locator('#impact-result svg')).toHaveCount(1);
 await expect(page.locator('#impact-result .impact-line')).not.toHaveCount(0);
 await expect(page.locator('#impact-result .impact-baseline')).toHaveCount(1);
 await page.locator('#impact-type').selectOption('bar');await expect(page.locator('#impact-result .impact-bar')).not.toHaveCount(0);
 await page.locator('#impact-type').selectOption('line');await page.locator('#impact-mode').selectOption('raw');await expect(page.locator('#impact-result svg')).toHaveCount(2);
 await page.locator('#impact-mode').selectOption('dual');await expect(page.locator('#impact-result svg')).toHaveCount(1);await expect(page.locator('#impact-result')).toContainText('Dual-axis overlay');
 await page.locator('#impact-type').selectOption('bar');await expect(page.locator('#impact-result svg')).toHaveCount(2);await expect(page.locator('#impact-result')).toContainText('Bar selection uses separate scales');
 await page.locator('#impact-type').selectOption('auto');await page.locator('#impact-mode').selectOption('index');
 await page.locator('#impact-factor').selectOption('development');
 await expect(page.locator('#impact-result')).toContainText('2015 = 100');
 await page.locator('#impact-invest').selectOption('fdi');
 await expect(page.locator('#impact-result')).toContainText('signed values');
 await expect(page.locator('#impact-result svg')).toHaveCount(2);
 await page.locator('#impact-invest').selectOption('capex');
 await page.locator('#impact-factor').selectOption('innovation');
 await expect(page.locator('#impact-result')).toContainText('2023 = 100');
 await page.locator('#impact-result summary').click();
 await expect(page.locator('#impact-result')).toContainText('Not reported');
 await page.locator('#impact-start').fill('2025');await page.locator('#impact-end').fill('2024');
 await expect(page.locator('#impact-export')).toBeDisabled();
 await page.locator('#impact-reset').click();
 const dl=page.waitForEvent('download');await page.locator('#impact-export').click();expect((await dl).suggestedFilename()).toBe('ire-investment-impact.csv');
 await page.screenshot({path:'test-results/investment-impact-desktop.png',fullPage:true});
 await page.getByRole('button',{name:'Investment Outlook',exact:true}).click();
 await expect(page.locator('#impact-result')).toHaveCount(0);
 await page.getByRole('button',{name:'Investment Impact Explorer',exact:true}).click();await expect(page.locator('#impact-result')).toContainText('2017 = 100');
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
});

test('Alpha candidate model benchmark, gated assessment and release evidence',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await page.getByRole('button',{name:'Investment Outlook',exact:true}).click();
 await expect(page.getByRole('heading',{name:'National investment model benchmark'})).toBeVisible();
 await expect(page.getByRole('heading',{name:'2025 untouched holdout'})).toBeVisible();
 await page.getByRole('button',{name:'Investor Discovery',exact:true}).click();
 await expect(page.locator('#pa-result')).toContainText('Score withheld');
 for(let i=0;i<8;i++)await page.locator('#pa-rate-'+i).selectOption('4');
 await page.locator('#pa-evidence').selectOption('reviewed');await page.locator('#pa-gate').selectOption('pass');
 await expect(page.locator('#pa-result')).toContainText('80/100');await expect(page.locator('#pa-result')).toContainText('Remains unqualified');
 await page.getByRole('button',{name:'Strategic Transformation Lab',exact:true}).click();
 await page.locator('#transform-stage-0').selectOption('2');
 await expect(page.locator('#transform-result')).toContainText('1 / 5');
 await page.locator('#transform-gate').selectOption('fail');await expect(page.locator('#transform-result')).toContainText('Resolve feasibility');
 await page.getByRole('button',{name:'Service assurance',exact:true}).click();await expect(page.getByRole('heading',{name:'Release readiness · v0.12.0'})).toBeVisible();
 await page.getByRole('button',{name:'Investment Performance',exact:true}).click();await expect(page.getByRole('heading',{name:'Investment effectiveness · descriptive intensity'})).toBeVisible();
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
});

test('Six-step analytical journey navigation and distinct workspaces',async({page})=>{await page.goto('http://127.0.0.1:8000/');const names=["Investment Performance","Investment Impact Explorer","Investment Outlook","Investment Allocation Lab","Investor Discovery","Strategic Transformation Lab"];await expect(page.getByRole('group',{name:'Analytical journey'}).getByRole('button')).toHaveText(names);await page.locator('#journey-0').click();await expect(page.locator('#impact-result')).toHaveCount(0);for(let i=0;i<names.length;i++){await expect(page.getByRole('group',{name:'Analytical journey'}).getByRole('button',{name:names[i],exact:true})).toHaveAttribute('aria-current','page');await expect(page.locator('.journey-navigation')).toContainText('step '+(i+1)+' of 6');if(i===2){await expect(page.locator('#alloc-results')).toHaveCount(0);await expect(page.locator('#impact-result')).toHaveCount(0);await page.locator('#outlook-horizon').selectOption('10')}if(i===3)await expect(page.locator('#alloc-period')).toHaveText('2027–2036');await page.locator('#journey-next').click()}await expect(page.getByRole('heading',{name:'Ireland at a glance'})).toBeVisible();});

test('Chart system: signed scales, partial periods, dynamic comparisons and mobile',async({page})=>{await page.goto('http://127.0.0.1:8000/');await expect(page.locator('.viz-svg').first()).toBeVisible();await expect(page.locator('.viz-highlight')).toContainText('H1 2026');await page.getByRole('button',{name:'Investment Performance',exact:true}).click();await expect(page.getByText('Negative net transactions extend left of zero; positive transactions extend right.')).toBeVisible();const negative=page.locator('.viz-fill[style*="a13d35"]').first();await expect(negative).toBeVisible();await page.getByRole('button',{name:'Regions & partners',exact:true}).click();await expect(page.getByText('Red = contraction; green = growth. Shared signed scale.')).toBeVisible();await page.getByRole('button',{name:'Investment Allocation Lab',exact:true}).click();await expect(page.locator('.alloc-annual .viz-svg')).toBeVisible();await page.locator('#alloc-growth').fill('0');await expect(page.locator('#alloc-results')).toContainText('0 active sectors');await page.getByRole('button',{name:'National development',exact:true}).click();await page.locator('#la-query').fill('Kildare');await expect(page.locator('#la-results .viz-bars')).toContainText('572');await page.getByRole('button',{name:'Foresight',exact:true}).click();await expect(page.locator('#npv-result .viz-bars')).toBeVisible();await page.locator('#benefit').fill('0');await expect(page.locator('#npv-result .viz-fill[style*="a13d35"]').first()).toBeVisible();await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();});
