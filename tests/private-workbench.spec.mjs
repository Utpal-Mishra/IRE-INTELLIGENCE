import { test, expect } from '@playwright/test';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';

test('private offline workbench: search, explicit selection, graph, brief, coverage and outlook', async ({page}) => {
  const root=mkdtempSync(join(tmpdir(),'ire-workbench-'));
  const output=join(root,'workbench.html');
  try {
    execFileSync(process.env.IRE_TEST_PYTHON || 'python',['-m','ai_workflow.private_workbench','--output',output]);
    const errors=[], remote=[];
    page.on('pageerror',err=>errors.push(err.message));
    page.on('request',req=>{if(/^https?:/.test(req.url()))remote.push(req.url());});
    await page.goto(pathToFileURL(output).href);
    await expect(page.getByRole('heading',{name:'Select an entity'})).toBeVisible();
    await page.getByLabel('Search entities').fill('Analog Devices');
    await page.getByLabel('Entity type').selectOption('company');
    await expect(page.locator('#results button')).toHaveCount(1);
    await page.locator('#results button').click();
    await expect(page.locator('#content h2').first()).toHaveText('Analog Devices');
    await expect(page.locator('#content a').first()).toHaveAttribute('href',/^https:/);
    await page.getByRole('button',{name:'Relationships',exact:true}).click();
    await expect(page.getByRole('heading',{name:'One-hop relationship graph'})).toBeVisible();
    await expect(page.locator('.branch').first()).toBeVisible();
    await page.getByRole('button',{name:'Evidence brief',exact:true}).click();
    await expect(page.getByRole('heading',{name:'Source register'})).toBeVisible();
    await expect(page.getByRole('button',{name:'Print evidence brief'})).toBeVisible();
    await page.getByRole('button',{name:'Research coverage',exact:true}).click();
    await expect(page.getByRole('heading',{name:'Research coverage'})).toBeVisible();
    await expect(page.locator('#content .bar').first()).toBeVisible();
    await page.getByRole('button',{name:'Compare coverage',exact:true}).click();
    await expect(page.getByLabel('First entity')).toHaveValue('company:analog-devices');
    await page.getByLabel('Second entity').selectOption({index:1});
    await expect(page.getByRole('table')).toBeVisible();
    await expect(page.getByText('Shared shown sources',{exact:false})).toBeVisible();
    await page.getByRole('button',{name:'Conditional outlook',exact:true}).click();
    await page.getByLabel('Scenario',{exact:true}).selectOption('downside');
    await page.getByLabel('Horizon',{exact:true}).selectOption('10');
    await expect(page.locator('#content .metric').nth(1)).toContainText('100.0');
    await page.setViewportSize({width:390,height:844});
    expect(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
    expect(errors).toEqual([]);
    expect(remote).toEqual([]);
  } finally { rmSync(root,{recursive:true,force:true}); }
});
