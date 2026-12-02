import { test, expect } from '@playwright/test';
test('dashboard navigation, filters, calculations and exports',async({page})=>{
 await page.goto('http://127.0.0.1:8000/');
 await expect(page.getByRole('heading',{name:'Ireland at a glance'})).toBeVisible();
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
});
test('mobile viewport does not cause horizontal page overflow',async({page})=>{
 await page.setViewportSize({width:390,height:844});await page.goto('http://127.0.0.1:8000/');
 for(const name of ['Overview','Investment','Sectors','Regions & partners','Policy','Strategy lab','Evidence']){
 await page.getByRole('button',{name,exact:true}).click();
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 }
});
