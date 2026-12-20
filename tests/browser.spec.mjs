import { test, expect } from '@playwright/test';
const navGroups=[["Explore Ireland",["Overview","Investment","Sectors","Irish startups","Retention & Brexit"]],["Analytical journey",["Investment Performance","Investment Impact Explorer","Investment Outlook","Investment Allocation Lab","Investor Discovery","Strategic Transformation Lab"]],["National development",["Public explorer","National development","Regions & partners","Policy","Foresight","Research hub"]],["Evidence & service",["Evidence","Data status","Service assurance"]]];
async function openView(page,name){const group=navGroups.find(g=>g[1].includes(name));if(!group)throw Error('Unknown view '+name);const panel=page.locator('#nav .nav-secondary').filter({has:page.getByRole('button',{name,exact:true,includeHidden:true})});const category=page.getByRole('button',{name:'Category: '+group[0],exact:true});if(await category.getAttribute('aria-pressed')!=='true')await category.click();await page.locator('#nav .nav-secondary:not([hidden])').getByRole('button',{name,exact:true}).click();}

test('dashboard navigation, filters, calculations and exports',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await expect(page.getByRole('heading',{name:'Ireland at a glance'})).toBeVisible();
 await openView(page,'Public explorer');
 await expect(page.getByRole('heading',{name:'How growth reaches people'})).toBeVisible();
 await expect(page.getByText('€61,666',{exact:true})).toBeVisible();
 await openView(page,'Investment');
 await page.locator('#case-sector').selectOption('Semiconductors');
 await page.locator('#case-query').fill('Cork');
 await expect(page.locator('#cases')).toContainText('1 selected records');
 const downloaded=page.waitForEvent('download');await page.locator('#case-export').click();expect((await downloaded).suggestedFilename()).toBe('ire-investment-announcements.csv');
 await openView(page,'Regions & partners');
 await page.locator('[data-region="Midlands"]').click();
 await expect(page.locator('#region-detail')).toContainText('Midlands');
 await openView(page,'Policy');
 await page.locator('#policy-query').fill('National Development Plan');
 await expect(page.locator('#policy-list')).toContainText('National Development Plan');
 await openView(page,'Strategic Transformation Lab');
 await expect(page.locator('#scenario-result')).toContainText('3,500');await page.locator('#delivery').fill('101');await expect(page.locator('#scenario-result')).toContainText('within');
 await openView(page,'Evidence');
 await page.locator('#status').selectOption('Committed');await expect(page.locator('#evidence-table')).toContainText('Committed');
 await openView(page,'Data status');await expect(page.getByRole('heading',{name:'Evidence and service status'})).toBeVisible();
});
test('mobile viewport does not cause horizontal page overflow',async({page})=>{
 await page.setViewportSize({width:390,height:844});await page.goto('http://127.0.0.1:8000/');
 for(const name of ['Overview','Public explorer','National development','Investment','Irish startups','Retention & Brexit','Investment Performance','Investment Impact Explorer','Investment Outlook','Investment Allocation Lab','Investor Discovery','Sectors','Regions & partners','Policy','Strategic Transformation Lab','Foresight','Research hub','Evidence','Data status','Service assurance']){
 await openView(page,name);
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 }
});

test('desktop overview visual and keyboard checks',async({page})=>{await page.setViewportSize({width:1440,height:1000});await page.goto('http://127.0.0.1:8000/');await page.keyboard.press('Tab');await expect(page.locator('.skip')).toBeFocused();await page.keyboard.press('Enter');await expect(page.locator('#main')).toBeFocused();await page.screenshot({path:'test-results/overview-desktop.png',fullPage:true});await openView(page,'Public explorer');await page.screenshot({path:'test-results/public-explorer.png',fullPage:true});});

test('Phase 2 and 3 interactions and source exports',async({page})=>{await page.goto('http://127.0.0.1:8000/');await openView(page,'National development');await expect(page.locator('#la-results')).toContainText('31 authorities');await page.locator('#la-query').fill('Kildare');await expect(page.locator('#la-results')).toContainText('572 completions');await openView(page,'Foresight');await page.locator('#disc').fill('0');await expect(page.locator('#npv-result')).toContainText('Base: €100m');await openView(page,'Research hub');await page.locator('#rel-query').fill('Sartorius');await expect(page.locator('#rel-results')).toContainText('1 relationships');await page.locator('#research-query').fill('Kildare');await expect(page.locator('#research-results')).toContainText('1 matching observations');const dl=page.waitForEvent('download');await page.locator('#research-export').click();expect((await dl).suggestedFilename()).toBe('ire-research.json');});

test('Investment performance, group deduplication and export',async({page})=>{await page.goto('http://127.0.0.1:8000/');await openView(page,'Investment Performance');await expect(page.getByRole('heading',{name:"Capital, returns and Ireland's economic value"})).toBeVisible();await page.locator('#group-select').selectOption('Eli Lilly and Company');await expect(page.locator('#group-summary')).toContainText('USD 2,800m');await page.locator('#group-year').selectOption('2024');await expect(page.locator('#group-summary')).toContainText('USD 1,800m');await expect(page.locator('#group-results')).toContainText('Not disclosed');const dl=page.waitForEvent('download');await page.locator('#group-export').click();expect((await dl).suggestedFilename()).toBe('ire-group-investments.csv');});

test('Service assurance source inventory, filters and correction route',async({page})=>{await page.goto('http://127.0.0.1:8000/');await openView(page,'Service assurance');await expect(page.locator('#audit-results')).toContainText('58 of 58 sources');await page.locator('#audit-query').fill('CSO');await expect(page.locator('#audit-results')).not.toContainText('58 of 58 sources');await expect(page.locator('#audit-results')).toContainText('CSO');const dl=page.waitForEvent('download');await page.locator('#audit-export').click();expect((await dl).suggestedFilename()).toBe('ire-source-review.csv');await expect(page.getByRole('link',{name:'Report evidence or accessibility issue'})).toHaveAttribute('href',/issues\/new\/choose/);});

test('Day 1 outlook and prospect evidence',async({page})=>{await page.goto('http://127.0.0.1:8000/');await openView(page,'Investment Outlook');await expect(page.locator('#outlook-results')).toContainText('1,288 projects');await page.locator('#outlook-horizon').selectOption('10');await expect(page.locator('#outlook-results')).toContainText('2,675 projects');await openView(page,'Investor Discovery');await page.locator('#prospect-status').selectOption('unknown');await expect(page.locator('#prospect-results')).toContainText('6 research records');await page.locator('#prospect-status').selectOption('announced_irish_project');await expect(page.locator('#prospect-results')).toContainText('Form Energy');const dl=page.waitForEvent('download');await page.locator('#prospect-export').click();expect((await dl).suggestedFilename()).toBe('ire-prospect-screening.json');});

 test('Investment lifecycle navigation, year filters, sector timeline, startups, exits and 3-year horizon',async({page})=>{await page.goto('http://127.0.0.1:8000/');await expect(page.getByRole('button',{name:'Category: Analytical journey'})).toBeVisible();await page.locator('#journey-0').click();await expect(page.locator('#nav .nav-secondary:not([hidden])')).toHaveAttribute('aria-label','Analytical journey');await expect(page.locator('#group-results')).toBeVisible();await openView(page,'Investment');await page.locator('#case-year').selectOption('2023');await expect(page.locator('#cases')).toContainText('1 selected records');await openView(page,'Sectors');await page.locator('#industry-sector').selectOption('Financial services');await expect(page.locator('#industry-results')).toContainText('Barclays');await openView(page,'Irish startups');await page.locator('#startup-sector').selectOption('Financial services');await expect(page.locator('#startup-results')).toContainText('Blip Payments');await openView(page,'Retention & Brexit');await page.locator('#ret-kind').selectOption('Retail exit / migration');await expect(page.locator('#ret-results')).toContainText('2 documented event records');await expect(page.locator('#ret-results')).toContainText('Unassessed');await openView(page,'Investment Outlook');await page.locator('#outlook-horizon').selectOption('3');await expect(page.locator('#outlook-results')).toContainText('2029');await expect(page.locator('#outlook-results')).not.toContainText('2030');});

test('Sector allocation target, constraints, horizons and export',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await openView(page,'Investment Outlook');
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
 await openView(page,'Investment Impact Explorer');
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
 await openView(page,'Investment Outlook');
 await expect(page.locator('#impact-result')).toHaveCount(0);
 await openView(page,'Investment Impact Explorer');await expect(page.locator('#impact-result')).toContainText('2017 = 100');
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
});

test('Alpha candidate model benchmark, gated assessment and release evidence',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await openView(page,'Investment Outlook');
 await expect(page.getByRole('heading',{name:'National investment model benchmark'})).toBeVisible();
 await expect(page.getByRole('heading',{name:'2025 untouched holdout'})).toBeVisible();
 await openView(page,'Investor Discovery');
 await expect(page.locator('#pa-result')).toContainText('Score withheld');
 for(let i=0;i<8;i++)await page.locator('#pa-rate-'+i).selectOption('4');
 await page.locator('#pa-evidence').selectOption('reviewed');await page.locator('#pa-gate').selectOption('pass');
 await expect(page.locator('#pa-result')).toContainText('80/100');await expect(page.locator('#pa-result')).toContainText('Remains unqualified');
 await openView(page,'Strategic Transformation Lab');
 await page.locator('#transform-stage-0').selectOption('2');
 await expect(page.locator('#transform-result')).toContainText('1 / 5');
 await page.locator('#transform-gate').selectOption('fail');await expect(page.locator('#transform-result')).toContainText('Resolve feasibility');
 await openView(page,'Service assurance');await expect(page.getByRole('heading',{name:'Release readiness · v0.22.0'})).toBeVisible();
 await openView(page,'Investment Performance');await expect(page.getByRole('heading',{name:'Investment effectiveness · descriptive intensity'})).toBeVisible();
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
});

test('Six-step analytical journey navigation and distinct workspaces',async({page})=>{await page.goto('http://127.0.0.1:8000/');const names=["Investment Performance","Investment Impact Explorer","Investment Outlook","Investment Allocation Lab","Investor Discovery","Strategic Transformation Lab"];await page.locator('#journey-0').click();await expect(page.locator('#nav .nav-secondary:not([hidden])').getByRole('button')).toHaveText(names);await expect(page.locator('#impact-result')).toHaveCount(0);for(let i=0;i<names.length;i++){await expect(page.getByRole('group',{name:'Analytical journey'}).getByRole('button',{name:names[i],exact:true})).toHaveAttribute('aria-current','page');await expect(page.locator('.journey-navigation')).toContainText('step '+(i+1)+' of 6');if(i===2){await expect(page.locator('#alloc-results')).toHaveCount(0);await expect(page.locator('#impact-result')).toHaveCount(0);await page.locator('#outlook-horizon').selectOption('10')}if(i===3)await expect(page.locator('#alloc-period')).toHaveText('2027–2036');await page.locator('#journey-next').click()}await expect(page.getByRole('heading',{name:'Ireland at a glance'})).toBeVisible();});

test('Chart system: signed scales, partial periods, dynamic comparisons and mobile',async({page})=>{await page.goto('http://127.0.0.1:8000/');await expect(page.locator('.viz-svg').first()).toBeVisible();await expect(page.locator('.viz-highlight')).toContainText('H1 2026');await openView(page,'Investment Performance');await expect(page.getByText('Negative net transactions extend left of zero; positive transactions extend right.')).toBeVisible();const negative=page.locator('.viz-fill[style*="a13d35"]').first();await expect(negative).toBeVisible();await openView(page,'Regions & partners');await expect(page.getByText('Red = contraction; green = growth. Shared signed scale.')).toBeVisible();await openView(page,'Investment Allocation Lab');await expect(page.locator('.alloc-annual .viz-svg')).toBeVisible();await page.locator('#alloc-growth').fill('0');await expect(page.locator('#alloc-results')).toContainText('0 active sectors');await openView(page,'National development');await page.locator('#la-query').fill('Kildare');await expect(page.locator('#la-results .viz-bars')).toContainText('572');await openView(page,'Foresight');await expect(page.locator('#npv-result .viz-bars')).toBeVisible();await page.locator('#benefit').fill('0');await expect(page.locator('#npv-result .viz-fill[style*="a13d35"]').first()).toBeVisible();await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();});

test('Two-tier navigation, category memory, keyboard and mobile',async({page})=>{await page.goto('http://127.0.0.1:8000/');const categories=page.locator('#nav .nav-major button');await expect(categories).toHaveCount(4);await expect(page.locator('#nav .nav-secondary:not([hidden])')).toHaveCount(1);await expect(page.locator('#nav .nav-secondary:not([hidden]) button')).toHaveCount(5);await categories.nth(1).focus();await page.keyboard.press('Enter');await expect(page.locator('#nav .nav-secondary:not([hidden]) button')).toHaveCount(6);await openView(page,'Investment Outlook');await categories.nth(3).click();await expect(page.locator('#nav .nav-secondary:not([hidden]) button')).toHaveCount(3);await categories.nth(1).click();await expect(page.locator('#nav .nav-secondary:not([hidden]) button[aria-current=page]')).toHaveText('Investment Outlook');await page.locator('#journey-next').click();await expect(page.locator('#nav .nav-secondary:not([hidden]) button[aria-current=page]')).toHaveText('Investment Allocation Lab');await page.setViewportSize({width:390,height:844});await categories.nth(2).click();await expect(page.locator('#nav .nav-secondary:not([hidden]) button')).toHaveCount(6);expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();await openView(page,'Research hub');await expect(page.locator('#nav .nav-secondary:not([hidden]) button[aria-current=page]')).toHaveText('Research hub');await page.screenshot({path:'test-results/two-level-navigation-mobile.png',fullPage:false});await page.setViewportSize({width:1440,height:900});await page.screenshot({path:'test-results/two-level-navigation-desktop.png',fullPage:false});});

test('Compact left-aligned navigation keeps natural tab widths',async({page})=>{
 await page.setViewportSize({width:1905,height:1000});await page.goto('http://127.0.0.1:8000/');
 const categories=page.locator('#nav .nav-major button');
 async function checkRow(selector){const g=await page.locator(selector).evaluate(row=>{const r=row.getBoundingClientRect(),b=[...row.querySelectorAll('button')].map(el=>el.getBoundingClientRect());return {left:b[0].left-r.left,free:r.right-b.at(-1).right,width:r.width};});expect(g.left).toBeLessThanOrEqual(5);expect(g.free).toBeGreaterThan(g.width*.2);}
 await checkRow('#nav .nav-major');for(let i=0;i<4;i++){await categories.nth(i).click();await checkRow('#nav .nav-secondary:not([hidden])');}
 await page.setViewportSize({width:390,height:844});await openView(page,'Strategic Transformation Lab');await expect(page.locator('#nav .nav-secondary:not([hidden]) button[aria-current=page]')).toHaveText('Strategic Transformation Lab');expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
});


test('Consistent screen-space plot typography across chart families and viewport widths',async({page})=>{
 test.setTimeout(90000);
 await page.goto('http://127.0.0.1:8000/');
 const views=['Overview','Investment','Sectors','Regions & partners','Public explorer','National development','Investment Performance','Investment Impact Explorer','Investment Outlook','Investment Allocation Lab','Foresight'];
 async function verify(){
  await expect.poll(()=>page.evaluate(()=>{
   const errors=[];
   for(const svg of document.querySelectorAll('.impact-chart-scroll svg')){
    const scale=Math.hypot(svg.getScreenCTM().a,svg.getScreenCTM().b);
    for(const text of svg.querySelectorAll('text')){
     const heading=text.matches('svg>text:first-child, text[font-weight="600"]');
     const expected=heading?13:12;
     const actual=parseFloat(getComputedStyle(text).fontSize)*scale;
     if(Math.abs(actual-expected)>.2)errors.push([text.textContent,actual,expected]);
    }
   }
   for(const el of document.querySelectorAll('.viz-axis,.viz-caption,.viz-legend,.viz-summary,.viz-bar-row:not(.viz-axis),.viz-name,.viz-value,.alloc-legend,.alloc-sector,.alloc-pair,.alloc-bar,.chart-row')){
    const expected=el.matches('.viz-axis')?12:13;
    if(Math.abs(parseFloat(getComputedStyle(el).fontSize)-expected)>.1)errors.push([el.className,expected]);
   }
   return errors;
  })).toEqual([]);
 }
 for(const width of [1440,390,1905]){
  await page.setViewportSize({width,height:900});
  for(const view of views){await openView(page,view);await verify()}
  await openView(page,'Investment Impact Explorer');
  await page.locator('#impact-mode').selectOption('dual');await verify();
  await page.locator('#impact-type').selectOption('bar');await verify();
  await page.locator('#impact-reset').click();await verify();
  await openView(page,'Investment Outlook');
  await page.locator('#outlook-horizon').selectOption('10');await verify();
  await openView(page,'Investment Allocation Lab');
  await page.locator('#alloc-slider').focus();await page.keyboard.press('ArrowRight');await verify();
 }
});


test('Analytical Journey line plot audit: all six tabs, scaling and filter states',async({page})=>{
 test.setTimeout(90000);
 await page.goto('http://127.0.0.1:8000/');
 const views=[['Investment Performance',1],['Investment Impact Explorer',1],['Investment Outlook',5],['Investment Allocation Lab',1],['Investor Discovery',0],['Strategic Transformation Lab',0]];
 async function check(min){
  if(min===0)await expect(page.locator('.impact-chart-scroll svg')).toHaveCount(0);
  else await expect.poll(()=>page.locator('.impact-chart-scroll svg').count()).toBeGreaterThanOrEqual(min);
  await expect.poll(()=>page.evaluate(()=>{
   const errors=[];
   for(const svg of document.querySelectorAll('.impact-chart-scroll svg')){
    const scale=Math.hypot(svg.getScreenCTM().a,svg.getScreenCTM().b);
    for(const node of svg.querySelectorAll('polyline,line,circle')){
     if(getComputedStyle(node).vectorEffect!=='non-scaling-stroke')errors.push('scaled stroke');
     if(node.tagName==='circle'){
      const raw=Number(node.getAttribute('r')),expected=raw===4.3?4:raw;
      const actual=parseFloat(getComputedStyle(node).r)*scale;
      if(Math.abs(actual-expected)>.25&&!node.matches(':hover'))errors.push('scaled marker '+actual+' expected '+expected);
      if(!node.querySelector('title'))errors.push('missing exact-value tooltip');
     }
    }
    for(const label of svg.querySelectorAll('text')){
     const expected=label.matches('svg>text:first-child,text[font-weight="600"]')?13:12;
     if(Math.abs(parseFloat(getComputedStyle(label).fontSize)*scale-expected)>.2)errors.push('scaled label '+label.textContent);
    }
   }
   if(document.documentElement.scrollWidth>innerWidth+1)errors.push('page overflow');
   return errors;
  })).toEqual([]);
 }
 for(const width of [1440,390,1905]){
  await page.setViewportSize({width,height:900});
  for(const [name,count] of views){await openView(page,name);await check(count)}
  await openView(page,'Investment Impact Explorer');
  for(const mode of ['index','raw','dual']){await page.locator('#impact-type').selectOption('line');await page.locator('#impact-mode').selectOption(mode);await check(mode==='raw'?2:1)}
  await page.locator('#impact-type').selectOption('bar');await check(2);
  await openView(page,'Investment Outlook');
  for(const horizon of ['3','5','10']){await page.locator('#outlook-horizon').selectOption(horizon);await check(5)}
  await page.locator('#outlook-scenario').selectOption('upside');await check(5);
  await openView(page,'Investment Allocation Lab');
  await page.locator('#alloc-growth').fill('40');await check(1);
  await page.locator('#alloc-reset').click();await check(1);
 }
});


test('Sector contribution and company evidence: outcomes, periods, coverage, exports',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');await openView(page,'Investment Impact Explorer');
 await expect(page.locator('#oc-results')).toContainText('425,461');await expect(page.locator('#oc-results')).toContainText('15 / 17');
 await page.locator('#oc-mode').selectOption('share');await expect(page.locator('#oc-results')).toContainText('17.52%');
 await page.locator('#oc-metric').selectOption('nationalGva');await expect(page.locator('#oc-year')).toHaveValue('2025');await expect(page.locator('#oc-results')).toContainText('Industry excl. construction');
 await page.locator('#oc-mode').selectOption('change');await expect(page.locator('#oc-results')).toContainText('20,288');await expect(page.locator('#oc-results')).toContainText('GDP includes net product taxes');
 await page.locator('#oc-metric').selectOption('innovation');await expect(page.locator('#oc-mode')).toHaveValue('level');await expect(page.locator('#oc-results')).toContainText('4,163.2');
 await page.locator('#oc-metric').selectOption('rd');await expect(page.locator('#oc-results')).toContainText('3,759.9');
 await page.locator('#oc-company-sector').selectOption('Semiconductors');await expect(page.locator('#oc-company-results')).toContainText('2 selected announcement records');
 await page.locator('#oc-company-metric').selectOption('amount');await expect(page.locator('#oc-company-results')).toContainText('630');
 await page.locator('#oc-company-query').fill('Qualcomm');await expect(page.locator('#oc-company-results')).toContainText('1 selected announcement records');
 const dl=page.waitForEvent('download');await page.locator('#oc-export').click();expect((await dl).suggestedFilename()).toBe('ire-sector-contribution.csv');
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
});


test('Every rendered plot has explicit axis labels and current measurement units',async({page})=>{
 test.setTimeout(90000);
 await page.goto('http://127.0.0.1:8000/');
 const views=navGroups.flatMap(g=>g[1]);
 async function check(){
  await expect.poll(()=>page.evaluate(()=>{
   const errors=[];
   for(const svg of document.querySelectorAll('.impact-chart-scroll svg')){
    for(const axis of ['x','y'])if(!svg.querySelector('.plot-axis-title[data-axis="'+axis+'"]')?.textContent.trim())errors.push('missing '+axis+' title');
    const spec=svg.hasAttribute('data-line-spec')?JSON.parse(svg.getAttribute('data-line-spec')):null;
    const expected=spec?.opts?.xLabel||'Year';
    if(svg.querySelector('[data-axis="x"]')?.textContent!==expected)errors.push('unexpected time-axis label');
    if(expected==='Quarter'&&(!spec.years.every(v=>/^\d{4} Q[1-4]$/.test(v))))errors.push('invalid quarterly grain');
   }
   for(const bar of document.querySelectorAll('.viz-bars'))for(const axis of ['x','category','value'])if(!bar.querySelector('.plot-axis-title[data-axis="'+axis+'"]')?.textContent.trim())errors.push('missing bar '+axis+' title');
   if(document.documentElement.scrollWidth>innerWidth+1)errors.push('page overflow');
   return errors;
  })).toEqual([]);
 }
 for(const width of [1440,390]){
  await page.setViewportSize({width,height:900});
  for(const name of views){await openView(page,name);await check()}
  await openView(page,'Investment Performance');await expect(page.locator('.viz-svg [data-axis="y"]').first()).toContainText('Income / position (%)');
  await openView(page,'Investment Impact Explorer');
  await page.locator('#impact-type').selectOption('line');
  for(const mode of ['index','raw','dual']){await page.locator('#impact-mode').selectOption(mode);await check()}
  await expect(page.locator('#impact-result [data-axis="y-right"]')).toContainText('Right axis');
  await page.locator('#impact-type').selectOption('bar');await check();
  await page.locator('#oc-metric').selectOption('nationalGva');await expect(page.locator('#oc-results .plot-axis-title[data-axis="x"]')).toContainText('2024 prices');
  await page.locator('#oc-mode').selectOption('share');await expect(page.locator('#oc-results .plot-axis-title[data-axis="x"]')).toContainText('%');
  await page.locator('#oc-company-metric').selectOption('amount');await expect(page.locator('#oc-company-results .plot-axis-title[data-axis="x"]')).toContainText('€m');
  await openView(page,'Investment Outlook');await page.locator('#outlook-horizon').selectOption('10');await check();
  await openView(page,'Investment Allocation Lab');await expect(page.locator('.plot-allocation-axis [data-axis="x"]')).toContainText('constant 2024 prices');await page.locator('#alloc-growth').fill('40');await check();
 }
});


test('2025 annual refresh: foreign-sector jobs, latest vintage flows and coverage gaps',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await expect(page.locator('#annual-coverage-2025')).toContainText('2025 results expected early 2027');
 await openView(page,'Investment Impact Explorer');
 await page.locator('#oc-metric').selectOption('foreignJobs');
 await expect(page.locator('#oc-year')).toHaveValue('2025');
 await expect(page.locator('#oc-results')).toContainText('41,516');
 await expect(page.locator('#oc-results')).toContainText('306,679');
 await page.locator('#oc-mode').selectOption('change');await expect(page.locator('#oc-results')).toContainText('1,267');
 await expect(page.locator('#research-annual-2025')).toContainText('8.4369bn');
 await openView(page,'Investment Performance');await expect(page.locator('#fdi-annual-2025')).toContainText('47.8');
 await openView(page,'Public explorer');await expect(page.locator('#labour-annual-2025')).toContainText('2,832,900');await expect(page.locator('#housing-annual-2025')).toContainText('36,215');
 await openView(page,'National development');await expect(page.locator('#housing-annual-2025')).toBeVisible();
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
});

test('Investor ticker: evidence, footer placement, motion controls and reduced motion',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');const ticker=page.locator('#investor-ticker'),track=page.locator('#investor-ticker-track'),viewport=page.locator('#investor-ticker-viewport');
 await expect(ticker.locator('a.investor-ticker-name')).toHaveCount(12);
 await expect(ticker.locator('a.investor-ticker-name').first()).toHaveAttribute('href',/^https?:/);
 await expect(ticker.getByRole('link',{name:'Eli Lilly and Company — investment source',exact:true})).toHaveCount(1);
 await expect(ticker.getByRole('link',{name:'Qualcomm — investment source',exact:true})).toHaveCount(1);
 expect(await ticker.evaluate(e=>e.nextElementSibling.tagName)).toBe('FOOTER');
 await expect(ticker).toHaveAttribute('data-motion','running');await expect(track).toHaveCSS('animation-name','investor-scroll');
 await expect(ticker.locator('button')).toHaveCount(0);await expect(track).toHaveCSS('animation-duration','24s');await viewport.hover();await expect(track).toHaveCSS('animation-play-state','paused');await viewport.focus();await page.keyboard.press('Space');await expect(ticker).toHaveAttribute('data-motion','paused');await expect(track).toHaveCSS('animation-name','none');
 await expect(ticker.locator('ul[aria-hidden=true]')).toBeHidden();await page.keyboard.press('Space');await expect(ticker).toHaveAttribute('data-motion','running');await viewport.evaluate(e=>e.blur());await page.mouse.move(0,0);await expect(track).toHaveCSS('animation-name','investor-scroll');
 await openView(page,'Investment Impact Explorer');await expect(ticker).toHaveCount(1);await expect(ticker.locator('a.investor-ticker-name')).toHaveCount(12);
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 await page.emulateMedia({reducedMotion:'reduce'});await expect(ticker).toHaveAttribute('data-motion','paused');await expect(track).toHaveCSS('animation-name','none');
 await page.reload();await expect(ticker).toHaveAttribute('data-motion','paused');await expect(ticker.locator('button')).toHaveCount(0);await expect(viewport).toHaveAttribute('aria-label',/paused/);
});

test('Investor logos load locally with consistent dimensions and text fallback',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');const ticker=page.locator('#investor-ticker'),links=ticker.locator('a.investor-ticker-name');
 await expect(links).toHaveCount(12);
 const report=await (await page.request.get('http://127.0.0.1:8000/assets/logos/acquisition.json')).json();
 expect(report).toHaveLength(12);
 for(const r of report){const img=links.locator('img[src="assets/logos/'+r.file+'"]');await expect(img).toHaveCount(1);if(r.status==='ready'){await expect.poll(()=>img.evaluate(e=>e.complete&&e.naturalWidth>0)).toBeTruthy();await expect(img).toHaveCSS('object-fit','contain')}else{await expect(img).toBeHidden();await expect(img.locator('xpath=following-sibling::span')).toBeVisible()}}
 expect(await links.evaluateAll(nodes=>new Set(nodes.map(n=>Math.round(n.getBoundingClientRect().width))).size)).toBe(1);
 await expect(ticker.locator('button')).toHaveCount(0);await page.locator('#investor-ticker').scrollIntoViewIfNeeded();await page.screenshot({path:'test-results/investor-logo-ticker.png',fullPage:false});
});

test('Reviewed survey data and uncalibrated allocation context',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await openView(page,'Investment Impact Explorer');
 await page.locator('#impact-factor').selectOption('survey_aes_pft_23');
 await page.locator('#impact-mode').selectOption('raw');
 await expect(page.locator('#impact-result')).toContainText('AES permanent full-time employment');
 await page.getByText('Enterprise survey evidence · historical coverage and disclosure',{exact:true}).click();
 await expect(page.getByText('Unexpected 2025 cells',{exact:false})).toBeVisible();
 await openView(page,'Investment Allocation Lab');
 await page.getByText('Observed sector evidence · not allocation weights',{exact:true}).click();
 await expect(page.getByText('Simulation assumptions are unchanged.',{exact:false})).toBeVisible();
});
test('Corporate lifecycle registers distinguish delivered, approximate and potential evidence',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await openView(page,'Retention & Brexit');
 await expect(page.locator('#ci-delivery-results')).toContainText('7 selected project cohorts');
 await page.locator('#ci-delivery-query').fill('Freudenberg');
 await expect(page.locator('#ci-delivery-results')).toContainText('2 selected project cohorts');
 await expect(page.locator('#ci-delivery-results')).toContainText('100%');
 await page.locator('#ci-delivery-query').fill('Dexcom');
 await expect(page.locator('#ci-delivery-results')).toContainText('Almost 500');
 await expect(page.locator('#ci-delivery-results')).toContainText('Not assessed');
 const dl=page.waitForEvent('download');await page.locator('#ci-delivery-export').click();expect((await dl).suggestedFilename()).toBe('ire-investment-delivery.csv');
 await openView(page,'Investment Performance');
 await page.locator('#ci-entity-group').selectOption({label:'Analog Devices, Inc.'});
 await expect(page.locator('#ci-entity-results')).toContainText('7 selected filing-listed Irish entities');
 await openView(page,'Irish startups');
 await expect(page.getByText('Potential ceiling · not secured',{exact:true})).toBeVisible();
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
});
test('Predictive benchmark screen, holdout, ten-year abstention and API export',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await openView(page,'Investment Outlook');
 await expect(page.locator('#pi-results')).toContainText('Screened experimental benchmark');
 await expect(page.locator('#pi-results')).toContainText('Holdout origin');
 await page.locator('#pi-horizon').selectOption('10');
 await expect(page.locator('#pi-results')).toContainText('Benchmark withheld');
 await expect(page.locator('#pi-results')).not.toContainText('Observed-error sensitivity range');
 await page.locator('#pi-measure').selectOption('exports');
 await page.locator('#pi-horizon').selectOption('5');
 await expect(page.locator('#pi-results')).toContainText('Screened experimental benchmark');
 const dl=page.waitForEvent('download');await page.locator('#pi-export').click();expect((await dl).suggestedFilename()).toBe('ire-predictive-benchmark.json');
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 const response=await page.request.get('http://127.0.0.1:8000/api/v1/predictive.json');
 expect(response.ok()).toBeTruthy(); const j=await response.json();expect(j.release).toBe('0.22.0');expect(j.series.length).toBe(104);
});

test('Strategic allocation preferences, stress, abstention and API',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await openView(page,'Investment Allocation Lab');
 await expect(page.locator('#so-results')).toContainText('Recommendation withheld');
 await expect(page.locator('#so-results')).toContainText('Reoptimised under stress');
 await page.locator('#so-stress').fill('100');
 await expect(page.locator('#so-results')).toContainText('Shortfall');
 await page.locator('#so-w-0').fill('0'); await page.locator('#so-w-1').fill('0'); await page.locator('#so-w-2').fill('0'); await page.locator('#so-w-3').fill('0');
 await expect(page.locator('#so-export')).toBeDisabled();
 await page.locator('#so-reset').click();
 const dl=page.waitForEvent('download');await page.locator('#so-export').click();expect((await dl).suggestedFilename()).toBe('ire-strategic-allocation.json');
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 const r=await page.request.get('http://127.0.0.1:8000/api/v1/strategic-allocation.json');expect(r.ok()).toBeTruthy(); const j=await r.json();expect(j.release).toBe('0.22.0');expect(j.policy_recommendation).toBeNull();
});

test('Linked profiles, geography, survey grain, source scope and API',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await openView(page,'Investment');
 await expect(page.locator('#profile-section')).toContainText('31');
 await page.locator('#pr-query').fill('Freudenberg');
 await page.locator('#pr-id').selectOption('freu-2024');
 await expect(page.locator('#pr-result')).toContainText('100% of reported planned roles');
 await page.getByRole('button',{name:'View company profile',exact:true}).click();
 await expect(page.locator('#pr-result')).toContainText('Freudenberg Medical');
 await page.locator('#pr-query').fill('Analog Devices');
 await expect(page.locator('#pr-result')).toContainText('Property, plant and equipment');
 await expect(page.locator('#pr-result')).toContainText('distributor/OEM');
 await page.locator('#pr-type').selectOption('survey');
 await page.locator('#pr-query').fill('Medical Devices');
 await expect(page.locator('#pr-result')).toContainText('AES');
 await page.locator('#pr-type').selectOption('theme');
 await page.locator('#pr-query').fill('Semiconductors');
 await expect(page.locator('#pr-result')).toContainText('not a validated statistical crosswalk');
 const dl=page.waitForEvent('download');await page.locator('#pr-export').click();expect((await dl).suggestedFilename()).toBe('ire-investment-profile.json');
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 const response=await page.request.get('http://127.0.0.1:8000/api/v1/profiles.json');expect(response.ok()).toBeTruthy(); const j=await response.json();expect(j.release).toBe('0.22.0');expect(j.coverage.profile_records).toBe(35);expect(j.coverage.actual_spend).toBe(0);
});

test('institutional shell, curated global search, and profile summaries',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await expect(page.locator('header')).toHaveCSS('background-color','rgb(16, 47, 41)');
 const search=page.getByRole('searchbox',{name:'Find a section or profile'});
 await search.fill('Investment Impact Explorer');
 await page.locator('#workspace-results button').first().click();
 await expect(page.getByRole('heading',{name:'How do economic outcomes evolve alongside investment?'})).toBeVisible();
 await search.fill('company profile');
 await page.locator('#workspace-results button').first().click();
 await expect(page.locator('#pr-type')).toHaveValue('client');
 await expect(page.locator('#pr-result .profile-fact')).toHaveCount(3);
 await search.fill('zzzzxyz');await expect(page.locator('#workspace-results')).toContainText('No matching');
 await search.press('Escape');await expect(page.locator('#workspace-results')).toBeHidden();
 await page.setViewportSize({width:390,height:844});await openView(page,'Overview');
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(391);
 await page.screenshot({path:'test-results/institutional-mobile.png',fullPage:false});
 await page.setViewportSize({width:1440,height:1000});
 await page.screenshot({path:'test-results/institutional-desktop.png',fullPage:false});
});

test('shared line plots expose exact values and retain axis units',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 const plot=page.locator('.viz-series').first();
 await expect(plot.locator('svg .plot-axis-title[data-axis="y"]')).not.toBeEmpty();
 await expect(plot.locator('.plot-data summary')).toContainText('View plotted values');
 await plot.locator('.plot-data summary').click();
 await expect(plot.locator('.plot-data table')).toBeVisible();
 await expect(plot.locator('.plot-grid').first()).toHaveCSS('stroke','rgb(219, 228, 233)');
});

test('Adaptive shared charts fit narrow cards and preserve every observation',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 const plot=page.locator('.adaptive-chart').first();
 const points=await plot.locator('circle').count();expect(points).toBe(11);
 for(const width of [1440,390,1905]){
  await page.setViewportSize({width,height:900});
  await expect.poll(()=>plot.evaluate(svg=>Math.abs(svg.viewBox.baseVal.width-svg.parentElement.clientWidth))).toBeLessThan(5);
  await expect(plot.locator('circle')).toHaveCount(points);
  await expect.poll(()=>plot.evaluate(svg=>svg.parentElement.scrollWidth-svg.parentElement.clientWidth)).toBeLessThan(3);
  await expect(plot.locator('text').filter({hasText:'2025'})).toHaveCount(1);
 }
 await page.screenshot({path:'test-results/adaptive-overview.png',fullPage:false});
});

test('Comparison workspace preserves evidence grain and exports source records',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 const search=page.getByRole('searchbox',{name:'Find a section or profile'});await search.fill('Compare investment evidence');await page.locator('#workspace-results button').first().click();
 await expect(page.locator('#cmp-result')).toContainText('No amount difference or ranking');
 await page.locator('#cmp-b').selectOption(await page.locator('#cmp-a').inputValue());
 await expect(page.locator('#cmp-result')).toContainText('Choose two distinct records');
 await expect(page.locator('#cmp-export')).toBeDisabled();
 await page.locator('#cmp-type').selectOption('client');
 await expect(page.locator('#cmp-result')).toContainText('Coverage counts are not business performance');
 await expect(page.locator('#cmp-result')).toContainText('Ireland · issuer-reported evidence');
 await page.locator('#cmp-type').selectOption('survey');
 await expect(page.locator('#cmp-result')).toContainText('shared reported years');
 await page.locator('#cmp-measure').selectOption('employment');
 await expect(page.locator('#cmp-result .viz-svg')).toBeVisible();
 await expect(page.locator('#cmp-result')).toContainText('Missing/suppressed observations remain gaps');
 const dl=page.waitForEvent('download');await page.locator('#cmp-export').click();expect((await dl).suggestedFilename()).toBe('ire-profile-comparison.json');
 const aes=await page.locator('#cmp-b option').evaluateAll(opts=>opts.find(o=>o.value.startsWith('aes:')).value);
 await page.locator('#cmp-b').selectOption(aes);await expect(page.locator('#cmp-result')).toContainText('No shared comparable measure');
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
});

test('Regional explorer switches evidence layers and links selected authorities',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');await openView(page,'Regions & partners');
 await page.locator('[data-region="Midlands"]').click();await expect(page.locator('#region-detail')).toContainText('-5.3%');await expect(page.locator('#region-detail')).toContainText('573');
 await expect(page.locator('#reg-table')).toContainText('Westmeath');
 await page.locator('#reg-layer').selectOption('housing');await expect(page.locator('[data-region="Midlands"]')).toContainText('573');
 await expect(page.locator('#reg-legend')).toContainText('absolute completions');
 const dl=page.waitForEvent('download');await page.locator('#reg-export').click();expect((await dl).suggestedFilename()).toBe('ire-regional-evidence.csv');
 await page.setViewportSize({width:390,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 await page.locator('#reg-national').click();await expect(page.locator('#la-region')).toHaveValue('Midlands');await expect(page.locator('#la-results')).toContainText('573');
});

test('historical national evidence and revised housing retain source and annual grain',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await expect(page.locator('#historical-impact')).toContainText('National historical evidence');
 await expect(page.locator('#historical-impact')).toContainText('2026 CSO publication vintage');
 await openView(page,'Investment Impact Explorer');
 await page.locator('#impact-factor').selectOption('growth');
 await expect(page.locator('#impact-result')).toContainText('Modified GNI*');
 await page.locator('#impact-factor').selectOption('national_employment');
 await expect(page.locator('#impact-result')).toContainText('Employment rate');
 await openView(page,'National development');
 await expect(page.locator('#historical-housing')).toContainText('36,215');
 await expect(page.locator('#historical-housing')).toContainText('2026 annual total is withheld');
 await openView(page,'Investment Allocation Lab');
 await expect(page.getByRole('heading',{name:'National evidence context for allocation'})).toBeVisible();
 const res=await page.request.get('http://127.0.0.1:8000/api/v1/historical-impact.json');
 expect(res.ok()).toBeTruthy(); const j=await res.json();
 expect(j.release).toBe('0.22.0'); expect(j.economy.rows.length).toBe(11); expect(j.housing.quarterly.length).toBe(47);
 expect(j.housing.annual.at(-1)).toEqual([2025,5874,18302,12039,36215]);
});

test('Investment accountability separates stock from delivery and fiscal concentration',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await openView(page,'Investment Performance');
 const a=page.locator('#accountability-results');
 await expect(a).toContainText('31 selected project cohorts');
 await page.locator('#accountability-query').fill('doTERRA');
 await expect(a).toContainText('65 people');
 await expect(a).toContainText('Not assessed');
 await expect(a).toContainText('not matched additional hires');
 await page.locator('#accountability-kind').selectOption('matched');
 await expect(a).toContainText('0 selected project cohorts');
 await page.locator('#accountability-query').fill('Freudenberg');
 await expect(a).toContainText('100%');
 const dl=page.waitForEvent('download');await page.locator('#accountability-export').click();expect((await dl).suggestedFilename()).toBe('ire-investment-accountability.json');
 await expect(page.locator('#fiscal-accountability')).toContainText('32,942');
 await openView(page,'Investment Impact Explorer');
 await page.locator('#impact-factor').selectOption('fiscal_2');
 await expect(page.locator('#impact-result')).toContainText('Top ten companies');
 await openView(page,'Investment');
 await page.locator('#pr-type').selectOption('client');
 await page.locator('#pr-query').fill('Dexcom');
 await expect(page.locator('#pr-result')).toContainText('438.8');
 await expect(page.locator('#pr-result')).toContainText('International (ex-US)');
 await page.locator('#pr-query').fill('Medtronic');
 await expect(page.locator('#pr-result')).toContainText('Irish customer location');
 const response=await page.request.get('http://127.0.0.1:8000/api/v1/accountability.json');expect(response.ok()).toBeTruthy();const j=await response.json();expect(j.release).toBe('0.22.0');expect(j.events.length).toBe(14);expect(j.financials.length).toBe(16);expect(j.fiscal.total_2025).toBe(32942);expect(j.projects.every(p=>p.actual_spend===null&&p.actual_jobs===null)).toBeTruthy();
});

test('Regional readiness maintains county and region grain and abstains on feasibility',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await openView(page,'Regions & partners');
 await page.locator('#rr-region').selectOption('West');
 await page.locator('#rr-county').selectOption('Galway');
 const r=page.locator('#rr-result');
 await expect(r).toContainText('West · workplace employment');
 await expect(r).toContainText('Athenry');
 await expect(r).toContainText('Site feasibility: not assessed');
 await page.locator('#rr-county').selectOption('Mayo');
 await expect(r).toContainText('No settlement-level water indication integrated for this county');
 const dl=page.waitForEvent('download');await page.locator('#rr-export').click();expect((await dl).suggestedFilename()).toBe('ire-regional-readiness.json');
 await openView(page,'Investment Allocation Lab');
 await expect(page.getByRole('heading',{name:'Regional feasibility evidence'})).toBeVisible();
 await page.locator('#go-regional-readiness').click();
 await expect(page.locator('#regional-readiness')).toBeVisible();
 const res=await page.request.get('http://127.0.0.1:8000/api/v1/regional-readiness.json');expect(res.ok()).toBeTruthy();const j=await res.json();
 expect(j.release).toBe('0.22.0');expect(j.counties.length).toBe(26);expect(j.water.length).toBe(19);expect(j.project_links.length).toBe(28);expect(j.unassigned_projects.length).toBe(3);
});

test('Public value explorer preserves ownership and population boundaries',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await openView(page,'Public explorer');
 const r=page.locator('#pv-result');
 await expect(r).toContainText('672,766');
 await page.locator('#pv-sector').selectOption('Industry');
 await expect(r).toContainText('156,999');
 await page.locator('#pv-year').selectOption('2023');
 await expect(r).toContainText('150,749');
 await page.locator('#pv-metric').selectOption('3');
 await expect(r).toContainText('165,137');
 await expect(page.locator('#public-value')).toContainText('No causal public ROI');
 const dl=page.waitForEvent('download');await page.locator('#pv-export').click();expect((await dl).suggestedFilename()).toBe('ire-public-value.json');
 await openView(page,'Investment Impact Explorer');
 await page.locator('#go-public-value').click();await expect(page.locator('#public-value')).toBeVisible();
 const res=await page.request.get('http://127.0.0.1:8000/api/v1/public-value.json');expect(res.ok()).toBeTruthy();const j=await res.json();expect(j.release).toBe('0.22.0');expect(j.sector_rows.length).toBe(8);expect(j.spend.published_total).toBe(83.8);
});

test('Resilience stress test uses isolated observed exposure and abstains on forecasts',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await openView(page,'Foresight');
 const r=page.locator('#risk-result');
 await expect(r).toContainText('32,942');
 await page.locator('#risk-shock').fill('0');await expect(r).toContainText('32,942');
 await page.locator('#risk-shock').fill('51');await expect(r).toContainText('Enter a reduction between 0 and 50%');await expect(page.locator('#risk-export')).toBeDisabled();
 await page.locator('#risk-reset').click();await expect(page.locator('#risk-shock')).toHaveValue('10');
 await page.locator('#risk-exposure').selectOption('computer-services');await expect(r).toContainText('517,299');await expect(r).toContainText('Not a forecast');
 await expect(page.locator('#resilience')).toContainText('narrative says €312.6bn');
 const dl=page.waitForEvent('download');await page.locator('#risk-export').click();expect((await dl).suggestedFilename()).toBe('ire-resilience-scenario.json');
 await openView(page,'Investment Allocation Lab');await page.locator('#go-resilience').click();await expect(page.locator('#resilience')).toBeVisible();
 const res=await page.request.get('http://127.0.0.1:8000/api/v1/resilience.json');expect(res.ok()).toBeTruthy();const j=await res.json();expect(j.release).toBe('0.22.0');expect(j.exposures.length).toBe(11);expect(j.exposures.filter(e=>e.scenario).length).toBe(9);
});
