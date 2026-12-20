const {test,expect}=require('@playwright/test');
test('fresh citizen can register and navigate community features',async({page})=>{
 page.on('pageerror',e=>console.log('Browser error:',e.message));
 page.on('response',r=>{if(r.url().includes('/api/'))console.log('API',r.status(),new URL(r.url()).pathname)});
 await page.goto('http://127.0.0.1:5173/account');
 await page.getByRole('button',{name:'Register',exact:true}).click();
 await page.getByLabel('Email address').fill('reviewer-'+Date.now()+'@example.test');
 await page.locator('input[name=password]').fill('Demo-test-password-2026!');
 await page.getByRole('button',{name:'Create account'}).click();
 await expect(page.getByRole('heading',{name:'Your account'})).toBeVisible();
 await expect(page.getByText('citizen',{exact:true})).toBeVisible();
 expect(await page.evaluate(()=>Boolean(sessionStorage.getItem('pawguard_session')))).toBe(true);
 await page.getByRole('link',{name:'Demo tour',exact:true}).click();
 await expect(page.getByRole('heading',{name:'Explore PAWGUARD AI'})).toBeVisible();
 await expect(page.getByRole('link',{name:'Open feature'})).toHaveCount(11);
 await expect(page.getByText('Current role: citizen',{exact:false})).toBeVisible();
 await page.reload();
 await expect(page.getByText('Current role: citizen',{exact:false})).toBeVisible();
 await page.locator('main a[href="/shelters"]').click();
 await expect(page.getByRole('heading',{name:'Find a place of safety.'})).toBeVisible();
 await expect(page.getByRole('button',{name:'Search shelters'})).toBeVisible();
 const response=page.waitForResponse(r=>r.url().includes('/api/community/shelters')&&r.status()===200);
 await page.getByRole('button',{name:'Search shelters'}).click();
 await response;
 await page.goto('http://127.0.0.1:5173/command');
 await expect(page.getByRole('heading',{name:'Authorized rescue coordinators only'})).toBeVisible();
});

test('seeded community supports adoption and simulated giving',async({page,request})=>{
 const login=await request.post('http://127.0.0.1:8000/api/auth/login',{data:{email:'ci-admin@example.test',password:process.env.PAWGUARD_CI_ADMIN_PASSWORD}});
 expect(login.ok()).toBeTruthy();
 const {access_token}=await login.json();
 const seed=await request.post('http://127.0.0.1:8000/api/demo/seed',{headers:{Authorization:'Bearer '+access_token}});
 expect(seed.ok()).toBeTruthy();
 await page.goto('http://127.0.0.1:5173/account');
 await page.getByRole('button',{name:'Register',exact:true}).click();
 await page.getByLabel('Email address').fill('community-'+Date.now()+'@example.test');
 await page.locator('input[name=password]').fill('Demo-test-password-2026!');
 await page.getByRole('button',{name:'Create account'}).click();
 await expect(page.getByRole('heading',{name:'Your account'})).toBeVisible();
 await expect(page.getByText('citizen',{exact:true})).toBeVisible();
 await expect.poll(()=>page.evaluate(()=>Boolean(sessionStorage.getItem('pawguard_session')))).toBe(true);
 await page.getByRole('link',{name:'Adoption centre',exact:true}).click();
 const animal=page.locator('article').filter({has:page.getByRole('heading',{name:'DEMO - Milo',exact:true})});
 await animal.getByLabel('Application note').fill('CI demonstration application');
 await animal.getByRole('button',{name:'Apply to adopt (demo)'}).click();
 await expect(page.getByRole('status')).toContainText('Demo record saved');
 await page.getByRole('button',{name:'Applications',exact:true}).click();
 await expect(page.getByText('CI demonstration application',{exact:true})).toBeVisible();
 await page.goto('http://127.0.0.1:5173/donations');
 const campaign=page.locator('article').filter({has:page.getByRole('heading',{name:/Winter blankets/i})});
 await campaign.getByLabel('Simulated amount (INR)').fill('250');
 page.once('dialog',d=>d.accept());
 await campaign.getByRole('button',{name:'Record demo pledge'}).click();
 await expect(page.getByRole('status')).toContainText('No payment processed');
 await page.getByRole('button',{name:'Contribution history',exact:true}).click();
 await expect(page.getByRole('button',{name:'Export demo record'})).toBeVisible();
});


test('guided tour exposes honest backend readiness without fabricated predictions',async({page})=>{
 await page.goto('http://127.0.0.1:5173/account');
 await page.getByRole('button',{name:'Register',exact:true}).click();
 await page.getByLabel('Email address').fill('ready-'+Date.now()+'@example.test');
 await page.locator('input[name=password]').fill('Demo-test-password-2026!');
 await page.getByRole('button',{name:'Create account'}).click();
 await expect(page.getByRole('heading',{name:'Your account'})).toBeVisible();
 await expect.poll(()=>page.evaluate(()=>Boolean(sessionStorage.getItem('pawguard_session')))).toBe(true);
 await page.goto('http://127.0.0.1:5173/demo');
 await expect(page.getByRole('heading',{name:'Explore PAWGUARD AI'})).toBeVisible();
 await expect(page.getByText('Current role: citizen',{exact:false})).toBeVisible();
 await expect(page.getByRole('button',{name:/Refresh live readiness|Checking…/})).toBeVisible();
 await expect(page.getByText('Backend checked:',{exact:false})).toBeVisible();
 await expect(page.getByText('Runtime status: simulated only',{exact:false}).first()).toBeVisible();
 await expect(page.getByText('Runtime status: requires live request',{exact:false})).toBeVisible();
});

test('rescue operations stay protected from citizen access',async({page,request})=>{
 const email='map-'+Date.now()+'@example.test',password='Demo-test-password-2026!';
 const registration=await request.post('http://127.0.0.1:8000/api/auth/register',{data:{email,password}});
 expect(registration.status()).toBe(201);
 const login=await request.post('http://127.0.0.1:8000/api/auth/login',{data:{email,password}});
 const {access_token}=await login.json();
 const forbidden=await request.get('http://127.0.0.1:8000/api/rescue',{headers:{Authorization:'Bearer '+access_token}});
 expect(forbidden.status()).toBe(403);
 await page.goto('http://127.0.0.1:5173/command');
 await expect(page.getByRole('heading',{name:'Authorized rescue coordinators only'})).toBeVisible();
});
