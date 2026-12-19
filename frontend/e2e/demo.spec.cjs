const {test,expect}=require('@playwright/test');
test('fresh citizen can register and navigate community features',async({page})=>{
 await page.goto('http://127.0.0.1:5173/account');
 await page.getByRole('button',{name:'Register',exact:true}).click();
 await page.getByLabel('Email address').fill('reviewer-'+Date.now()+'@example.test');
 await page.locator('input[name=password]').fill('Demo-test-password-2026!');
 await page.getByRole('button',{name:'Create account'}).click();
 await expect(page.getByRole('heading',{name:'Your account'})).toBeVisible();
 await page.goto('http://127.0.0.1:5173/demo');
 await expect(page.getByRole('heading',{name:'Explore PAWGUARD AI'})).toBeVisible();
 await expect(page.getByRole('link',{name:'Open feature'})).toHaveCount(11);
 await page.goto('http://127.0.0.1:5173/shelters');
 const response=page.waitForResponse(r=>r.url().includes('/api/community/shelters')&&r.status()===200);
 await page.getByRole('button',{name:'Search shelters'}).click();
 await response;
 await page.goto('http://127.0.0.1:5173/command');
 await expect(page.getByRole('heading',{name:'Authorized rescue coordinators only'})).toBeVisible();
});
