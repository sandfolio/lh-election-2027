let commentProfile=null;
function openCommentFlow(state,seat,text,onPost){
 const loggedIn=Boolean(ratingVerifiedContact?.phone);
 const total=loggedIn?1:3;
 const phoneSvg='<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>';
 const userSvg='<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>';
 const lockSvg='<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>';
 const gSvg='<svg viewBox="0 0 48 48" width="22" height="22" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9 3.5l6.7-6.7C35.6 2.4 30.2 0 24 0 14.6 0 6.6 5.4 2.7 13.3l7.8 6C12.4 13.6 17.7 9.5 24 9.5z"/><path fill="#4285F4" d="M46.5 24.5c0-1.6-.1-3.1-.4-4.5H24v9h12.7c-.6 3-2.3 5.5-4.8 7.2l7.5 5.8c4.4-4.1 7.1-10.1 7.1-17.5z"/><path fill="#FBBC05" d="M10.5 28.7A14.5 14.5 0 0 1 9.5 24c0-1.6.3-3.2.8-4.7l-7.8-6A24 24 0 0 0 0 24c0 3.9.9 7.5 2.6 10.7l7.9-6z"/><path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.5-5.8c-2.1 1.4-4.8 2.3-8.4 2.3-6.3 0-11.6-4.2-13.5-9.9l-7.9 6C6.5 42.6 14.6 48 24 48z"/></svg>';
 const mailSvg='<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>';
 const prev=commentProfile||{};
 openDialog('अपनी राय पोस्ट करें',`<div class="cf" data-comment-flow>
  <div class="rating-progress rq-progress"><div class="rq-progress-text" data-cf-progress></div><div class="rq-segments" data-cf-segs style="grid-template-columns:repeat(${total},1fr)"></div></div>
  <form class="rq-card cf-step" data-cf-details>
   <div class="rq-head"><span class="rq-icon">${userSvg}</span><span class="rq-label">आपकी जानकारी</span></div>
   <h3 tabindex="-1">टिप्पणी के साथ आपका नाम और जगह दिखेगी</h3>
   <blockquote class="cf-preview">${esc(text)}</blockquote>
   <label class="cf-field"><span>नाम</span><input name="name" autocomplete="name" maxlength="80" required placeholder="अपना नाम लिखें" value="${esc(prev.name||ratingVerifiedContact?.name||'')}"></label>
   <label class="cf-field"><span>जगह</span><input name="location" autocomplete="address-level2" maxlength="100" required placeholder="शहर या इलाका" value="${esc(prev.location||seat?.name||'')}"></label>
  </form>
  <div class="cf-step cf-login" data-cf-login hidden>
   <div class="cf-login-aside">
    <h3 tabindex="-1">लॉग-इन करें और फायदे में रहें</h3>
    <svg class="cf-arrow" viewBox="0 0 120 16" width="120" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M0 8h118M110 1l8 7-8 7"/></svg>
    <ul><li>आपकी रुचि के अनुसार पर्सनलाइज्ड फीड मिलेगी</li><li>ब्रेकिंग न्यूज के साथ पल-पल की हर खबर रीयल टाइम मिलेगी</li><li>अपनी सीट पर टिप्पणी और रेटिंग पोस्ट कर सकेंगे</li></ul>
   </div>
   <form class="cf-login-main" data-cf-phone novalidate>
    <h4>लॉग-इन या साइन-अप करें</h4>
    <label class="cf-phone"><span class="cf-phone-icon">${phoneSvg}</span><span class="cf-cc"><i class="cf-flag" aria-hidden="true"></i>+91</span><span class="sr">मोबाइल नंबर</span><input name="phone" type="tel" inputmode="numeric" autocomplete="tel-national" maxlength="10" pattern="[6-9][0-9]{9}" required placeholder="अपना फोन नंबर एंटर करें" value="${esc(ratingVerifiedContact?.phone||'')}"></label>
    <p class="cf-error" data-cf-phone-error role="alert"></p>
    <p class="cf-terms">लॉगिन पूरा करने के बाद, आप हमारी <span class="cf-link">शर्तों</span> और <span class="cf-link">गोपनीयता नीति</span> से सहमत होते हैं।</p>
    <button class="primary cf-red" type="submit">जारी रखें</button>
    <div class="cf-or"><span>या</span></div>
    <button type="button" class="cf-alt" data-cf-social="Google">${gSvg}<span>Google के साथ जारी रखें</span></button>
    <button type="button" class="cf-alt" data-cf-social="ईमेल">${mailSvg}<span>ईमेल के साथ जारी रखें</span></button>
    <p class="cf-help">लॉग-इन करने में समस्या है? <span class="cf-link">मदद पाएं</span></p>
   </form>
  </div>
  <form class="rq-card cf-step" data-cf-otp hidden>
   <div class="rq-head"><span class="rq-icon">${lockSvg}</span><span class="rq-label">मोबाइल सत्यापन</span></div>
   <h3 tabindex="-1">सत्यापन कोड डालें</h3>
   <p class="rq-hint"><span data-cf-ending></span> पर खत्म होने वाले नंबर के लिए डेमो कोड <strong>${demoMobileOtp}</strong> डालें। कोई एसएमएस नहीं भेजा जाता।</p>
   <label class="cf-field"><span>सत्यापन कोड</span><input name="otp" inputmode="numeric" autocomplete="one-time-code" maxlength="6" pattern="[0-9]{6}" required placeholder="6 अंकों का कोड"></label>
   <p class="cf-error" data-cf-error role="alert"></p>
  </form>
  <div class="rq-actions" data-cf-actions><button type="button" class="secondary" data-cf-back>रद्द करें</button><button type="button" class="primary" data-cf-next>${loggedIn?'टिप्पणी पोस्ट करें':'आगे बढ़ें'}</button></div>
 </div>`,true);
 dialog.classList.add('comment-dialog');
 dialog.addEventListener('close',()=>dialog.classList.remove('comment-dialog','cf-wide'),{once:true});
 const close=dialog.querySelector('.close');
 close.classList.add('rating-close');close.setAttribute('aria-label','टिप्पणी बंद करें');
 close.innerHTML='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg>';
 const q=sel=>dialog.querySelector(sel);
 const details=q('[data-cf-details]'), login=q('[data-cf-login]'), phoneForm=q('[data-cf-phone]'), otpForm=q('[data-cf-otp]');
 const actions=q('[data-cf-actions]'), back=q('[data-cf-back]'), next=q('[data-cf-next]'), progress=q('[data-cf-progress]'), segs=q('[data-cf-segs]');
 const labels=['आपकी जानकारी','लॉग-इन','सत्यापन'];
 let step=0, profile=null, phone='';
 function show(i){
  step=i;
  [details,login,otpForm].forEach((el,j)=>el.hidden=j!==i);
  dialog.classList.toggle('cf-wide',i===1);
  progress.innerHTML=`<strong>चरण ${i+1} / ${total}</strong><span>${labels[i]}</span>`;
  segs.innerHTML=Array.from({length:total},(_,j)=>`<span class="${j<=i?'is-done':''}"></span>`).join('');
  actions.hidden=i===1;
  back.textContent=i===0?'रद्द करें':'पीछे';
  next.textContent=i===0?(loggedIn?'टिप्पणी पोस्ट करें':'आगे बढ़ें'):'सत्यापित करें और पोस्ट करें';
  dialog.querySelector('.dialog-body').scrollTop=0;
  [details,login,otpForm][i].querySelector('h3')?.focus();
 }
 function finish(){
  commentProfile=profile;
  dialog.close();
  onPost(profile);
  live.textContent='आपकी टिप्पणी पोस्ट हो गई।';
 }
 function submitDetails(){
  if(!details.reportValidity())return;
  profile={name:details.elements.name.value.trim(),location:details.elements.location.value.trim()};
  if(!profile.name||!profile.location){details.reportValidity();return;}
  if(loggedIn){finish();return;}
  show(1);
 }
 function submitOtp(){
  const err=q('[data-cf-error]');
  if(otpForm.elements.otp.value.trim()!==demoMobileOtp){err.textContent='कोड सही नहीं है। डेमो कोड '+demoMobileOtp+' डालें।';otpForm.elements.otp.focus();return;}
  err.textContent='';
  ratingVerifiedContact={name:profile.name,phone};
  finish();
 }
 details.addEventListener('submit',e=>{e.preventDefault();submitDetails();});
 otpForm.addEventListener('submit',e=>{e.preventDefault();submitOtp();});
 next.addEventListener('click',()=>{if(step===0)submitDetails();else if(step===2)submitOtp();});
 back.addEventListener('click',()=>{if(step===0)dialog.close();else show(step===2?1:0);});
 phoneForm.addEventListener('submit',e=>{
  e.preventDefault();
  const input=phoneForm.elements.phone, err=q('[data-cf-phone-error]');
  phone=input.value.trim();
  if(!/^[6-9][0-9]{9}$/.test(phone)){err.textContent='10 अंकों का सही मोबाइल नंबर डालें।';input.focus();return;}
  err.textContent='';
  q('[data-cf-ending]').textContent='…'+phone.slice(-4);
  otpForm.reset();
  show(2);
 });
 dialog.querySelectorAll('[data-cf-social]').forEach(b=>b.addEventListener('click',()=>{
  phone=b.dataset.cfSocial;ratingVerifiedContact={name:profile.name,phone};finish();
 }));
 show(0);
}
