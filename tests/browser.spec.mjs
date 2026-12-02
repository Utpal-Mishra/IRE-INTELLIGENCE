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
 await expect(page.locator('#policy-list')).toContainText('1 policies');
 await page.getByRole('button',{name:'Strategy lab',exact:true}).click();
 await expect(page.locator('#scenario-result')).toContainText('3,500');await page.locator('#delivery').fill('101');await expect(page.locator('#scenario-result')).toContainText('within');
 await page.getByRole('button',{name:'Evidence',exact:true}).click();
 await page.locator('#status').selectOption('Committed');await expect(page.locator('#evidence-table')).toContainText('Committed');
 await page.getByRole('button',{name:'Data status',exact:true}).click();await expect(page.getByRole('heading',{name:'Evidence and service status'})).toBeVisible();
});
test('mobile viewport does not cause horizontal page overflow',async({page})=>{
 await page.setViewportSize({width:390,height:844});await page.goto('http://127.0.0.1:8000/');
 for(const name of ['Overview','Public explorer','Investment','Sectors','Regions & partners','Policy','Strategy lab','Evidence','Data status']){
 await page.getByRole('button',{name,exact:true}).click();
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 }
});

test('desktop overview visual and keyboard checks',async({page})=>{await page.setViewportSize({width:1440,height:1000});await page.goto('http://127.0.0.1:8000/');await page.keyboard.press('Tab');await expect(page.locator('.skip')).toBeFocused();await page.keyboard.press('Enter');await expect(page.locator('#main')).toBeFocused();await page.screenshot({path:'test-results/overview-desktop.png',fullPage:true});await page.getByRole('button',{name:'Public explorer',exact:true}).click();await page.screenshot({path:'test-results/public-explorer.png',fullPage:true});});
