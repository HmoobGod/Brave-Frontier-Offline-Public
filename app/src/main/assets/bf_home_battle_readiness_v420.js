/* BF_HOME_BATTLE_READINESS_V420 */
(() => {
  'use strict';
  if (window.BFHomeBattleReadinessV420) return;
  // A read-only Home panel. Never choose a quest, save, start combat or Auto.
  const home=document.getElementById('bf-home');
  const story=home?.querySelector('.bf-scene-story');
  const explore=home?.querySelector('.bf-scene-explore');
  const campaign=window.BFGrandGaiaCampaignV100;
  const archive=window.BFOriginalGlobalQuestEnergyV14300;
  // v638 Home layout: Story may be the same live section reparented directly
  // after playable Summon, before the archived, locked location previews.
  // Require the exact Home-owned order; do not relax the source/mission gates.
  const places=explore?.querySelector(':scope > .bf-scene-places');
  const summon=places?.querySelector(':scope > button.bf-scene-featured[data-bf-goto="summon"]');
  const archiveLabel=places?.querySelector(':scope > .bf-scene-archive-label');
  const originalStoryPosition=story?.parentElement===explore?.parentElement;
  const questFirstStoryPosition=places?.parentElement===explore &&
    story?.parentElement===places && summon?.nextElementSibling===story &&
    story?.nextElementSibling===archiveLabel;
  if(!story || !explore || !(originalStoryPosition || questFirstStoryPosition) ||
     !window.BF_homeNav || !campaign ||
     !archive || typeof campaign.nextPlayable!=='function' ||
     typeof campaign.summary!=='function' ||
     typeof archive.lookup!=='function' ||
     typeof P==='undefined' || P?.version!==7 ||
     typeof QUESTS==='undefined' || !Array.isArray(QUESTS) ||
     QUESTS.length!==106) return;

  const style=document.createElement('style');
  style.id='bf420-home-readiness-style';
  style.textContent=[
    '#bf420-home-readiness{box-sizing:border-box;max-width:100%;margin:10px 0;',
    'padding:11px 10px;border:1px solid #ba9656;border-radius:7px;',
    'background:linear-gradient(145deg,#25364b,#151e2f);color:#f6e5c2;',
    'font:12px/1.45 Arial,sans-serif;overflow-wrap:anywhere}',
    '#bf420-home-readiness h3{font:800 15px Georgia,serif;margin:0 0 7px;',
    'color:#ffe1aa}',
    '#bf420-home-readiness .bf420-row{margin:6px 0;display:flex;',
    'gap:6px;justify-content:space-between;flex-wrap:wrap}',
    '#bf420-home-readiness .bf420-row strong{color:#f9e4b5}',
    '#bf420-home-clears{margin:7px 0 3px;color:#dbe9fa;font-weight:700}',
    '#bf420-home-clear-bar{display:block;box-sizing:border-box;width:100%;',
    'height:13px;margin:0 0 8px;accent-color:#d8b36d}',
    '#bf420-home-clear-bar[hidden]{display:none!important}',
    '#bf420-home-readiness .bf420-actions{display:grid;',
    'grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin:10px 0 0}',
    '#bf420-home-readiness button{box-sizing:border-box;min-height:44px;',
    'min-width:0;max-width:100%;padding:8px 6px;white-space:normal;',
    'color:#ffedc5;background:#43566d;border:1px solid #c9a973;',
    'border-radius:5px;font:800 11px Arial,sans-serif;cursor:pointer}',
    '#bf420-home-readiness button:disabled{opacity:.5;cursor:not-allowed}',
    '#bf420-home-readiness button:focus-visible{outline:3px solid #a7e2ff}',
    '#bf420-home-readiness .bf420-hint{display:block;color:#ffe7b7;font:11px/1.5 Arial,sans-serif;margin:8px 0 0}',
    '#bf420-home-readiness .bf420-hint[hidden]{display:none!important}',
    '#bf420-home-readiness .bf420-note{display:block;font:10px/1.5 Arial,sans-serif;',
    'color:#cedbea;margin:7px 0 0}',
    '@media(max-width:340px){#bf420-home-readiness .bf420-actions{',
    'grid-template-columns:1fr}}'
  ].join('');
  const card=document.createElement('section');
  card.id='bf420-home-readiness';
  card.setAttribute('aria-label','Source-checked Home mission and squad readiness');
  const heading=document.createElement('h3');
  heading.textContent='NEXT ADVENTURE · MANUAL PREVIEW';
  const mission=document.createElement('div');
  mission.id='bf420-home-mission';
  mission.className='bf420-row';
  mission.setAttribute('role','status');
  mission.setAttribute('aria-live','polite');
  const party=document.createElement('div');
  party.id='bf420-home-party';
  party.className='bf420-row';
  // v459: existing local DEMO clear receipts, not original native wins.
  const clearLabel=document.createElement('p');
  clearLabel.id='bf420-home-clears';
  clearLabel.setAttribute('aria-live','polite');
  const clearBar=document.createElement('progress');
  clearBar.id='bf420-home-clear-bar';
  clearBar.max=106;
  clearBar.setAttribute('aria-label','Local DEMO story mission clears');
  const actions=document.createElement('div');
  actions.className='bf420-actions';
  const questButton=document.createElement('button');
  questButton.id='bf420-home-quest';
  questButton.type='button';
  questButton.textContent='VIEW QUEST · MANUAL';
  const unitsButton=document.createElement('button');
  unitsButton.id='bf420-home-units';
  unitsButton.type='button';
  unitsButton.textContent='CHECK SQUAD';
  actions.append(questButton,unitsButton);
  const hint=document.createElement('p');
  hint.id='bf420-home-hint';hint.className='bf420-hint';hint.hidden=true;
  hint.setAttribute('role','status');hint.setAttribute('aria-live','polite');
  const note=document.createElement('small');
  note.className='bf420-note';
  note.textContent='2022 archived mission and Energy references only. '+
    'Enemy formations, rewards and battle logic remain an offline DEMO. '+
    'No automatic quest selection, combat or stamina spending.';
  card.append(heading,mission,party,clearLabel,clearBar,actions,hint,note);
  const reference=document.createElement('details');reference.id='bf420-source-totals';
  const referenceTitle=document.createElement('summary');referenceTitle.textContent='RECORDED NEXT-MISSION TOTALS · SOURCE REFERENCE';referenceTitle.style.minHeight='44px';
  const referenceText=document.createElement('p');referenceText.id='bf420-source-totals-text';reference.append(referenceTitle,referenceText);card.append(reference);
  function referenceDetails(){try{const current=snapshot();if(!current||current.complete)return null;const row=archive.lookup(current.missionId);if(!Array.isArray(row)||row.length!==8||row.some(n=>!Number.isSafeInteger(n)||n<0))return null;return Object.freeze({missionId:row[0],energy:row[4],exp:row[5],zel:row[6],karma:row[7],sourceYear:2022,displayOnly:true});}catch(_){return null;}}
  // Home first: do not push the original playable Quest/Summon artwork
  // below the viewport. Append this optional preview AFTER Adventure.
  explore.insertAdjacentElement('afterend',card);
  document.head.append(style);

  function snapshot(){
    try{
      if(archive.source?.year!==2022 ||
         archive.source?.recordCount!==106 ||
         archive.source?.sourceSha256!==
           'a1b36659dfc80bc6e1e0e244ba52b3c6d423b239cf684439a5488bf679764a66' ||
         archive.source?.staminaEnforced!==false ||
         !Array.isArray(P.squad) || P.squad.length>6 ||
         QUESTS.length!==106 ||
         typeof campaign.sourceEconomyReadiness!=='function' ||
         campaign.sourceEconomyReadiness()!==true ||
         typeof campaign.waveReadiness!=='function' ||
         !campaign.waveReadiness(QUESTS[0]?.missionId) ||
         !P.questClears || typeof P.questClears!=='object' ||
         Array.isArray(P.questClears)) return null;
      // The count is of unique, currently owned, valid squad members; a
      // malformed/duplicate/unowned slot never implies a playable actor.
      if(!Array.isArray(P.roster) || typeof effectiveUnit!=='function')return null;
      const seen=new Set();
      const filled=P.squad.reduce((count,id)=>{
        if(!Number.isSafeInteger(id)||id<=0||seen.has(id)||
           !P.roster.includes(id) || !effectiveUnit(id))return count;
        seen.add(id);
        return count+1;
      },0);
      // An invalid positive string/fraction/infinite count can fool the
      // legacy campaign summary into reporting 106/106. Require the complete
      // 106-entry DEMO clear ledger to be valid before showing progress.
      let cleared=0;
      for(const q of QUESTS){
        if(!Number.isSafeInteger(q?.missionId)||q.missionId<=0)return null;
        const count=P.questClears[q.missionId];
        if(count!==undefined&&
           (!Number.isSafeInteger(count)||count<0))return null;
        if(count>0)cleared++;
      }
      const progress=campaign.summary();
      if(progress?.total!==106 || !Number.isSafeInteger(progress.cleared) ||
         progress.cleared!==cleared || cleared>106)return null;
      const next=campaign.nextPlayable();
      if(next===null && cleared===106)
        return Object.freeze({complete:true,filled,cleared,
          missionId:null,waves:null,energy:null});
      if(!next || !Number.isSafeInteger(next.missionId) ||
         !Number.isSafeInteger(next.dungeonId) ||
         !Number.isSafeInteger(next.battles) || next.battles<1)return null;
      const matches=QUESTS.filter(q=>q?.missionId===next.missionId);
      if(matches.length!==1)return null;
      const q=matches[0],row=archive.lookup(next.missionId);
      if(!Array.isArray(row) || row.length!==8 ||
         row.some(v=>!Number.isSafeInteger(v)||v<0) ||
         ![q.missionId,q.dungeonId,q.requires,q.battles,
           q.energy,q.exp,q.zel,q.karma].every((v,i)=>v===row[i]) ||
         q.dungeonId!==next.dungeonId || q.battles!==next.battles ||
         typeof questUnlocked!=='function' || !questUnlocked(q))
        return null;
      const fromSource=window.BFGlobalQuestText?.sourceFor?.(q);
      const name=typeof fromSource?.mission?.name==='string' &&
        fromSource.mission.name.trim()?fromSource.mission.name.trim():'Mission '+q.missionId;
      return Object.freeze({complete:false,missionId:q.missionId,
        waves:row[3],energy:row[4],name:name.slice(0,90),filled,cleared});
    }catch(_){return null;}
  }
  // Explain the SAME fail-closed lock used for manual route controls.
  // Read-only and never a request to auto-start combat or change the save.
  function blockedReason(){
    // v640: the card may be hosted in the Menu extras section; only the
    // screen that actually shows the card may use its shortcuts.
    const host=card.closest('#bf-menu-home-extras')?'menu':'home';
    if(window.BF_homeNav?.current!==host)return host==='home'?
      'HOME NOT ACTIVE · Return Home to use these shortcuts.':
      'MENU NOT ACTIVE · Open Menu to use these shortcuts.';
    if(S?.busy===true)return 'TURN IN PROGRESS · Finish the current battle action first.';
    if(S?.auto===true)return 'AUTO BATTLE ACTIVE · Stop Auto before changing screens.';
    const repeat=window.BFGlobalQoLQuestRepeatV9800;
    if(repeat){
      if(typeof repeat.statusSnapshot!=='function')
        return 'REPEAT STATUS UNAVAILABLE · Home shortcuts are safely paused.';
      try{
        // v457: only an explicit boolean false confirms Repeat is idle.
        // A null/malformed provider response must not allow navigation.
        const status=repeat.statusSnapshot();
        if(status?.active===true)
          return 'AUTO REPEAT ACTIVE · Stop Repeat before changing screens.';
        if(status?.active!==false)
          return 'REPEAT STATUS UNAVAILABLE · Home shortcuts are safely paused.';
      }catch(_){return 'REPEAT STATUS UNAVAILABLE · Home shortcuts are safely paused.';}
    }
    return null;
  }
  function available(){return blockedReason()===null;}
  function squadDestination(){
    return typeof window.BFInnerScreens?.setTab==='function' &&
      document.getElementById('squadpicker') &&
      document.getElementById('bf-unit-tab-label');
  }
  function refresh(){
    const s=snapshot(),reason=blockedReason(),can=reason===null;
    const totals=referenceDetails();referenceText.textContent=totals?'Mission '+totals.missionId+' · recorded Energy '+totals.energy+' · EXP '+totals.exp+' · Zel '+totals.zel+' · Karma '+totals.karma+'. Source totals only; no stamina spent or rewards granted by this preview.':'Next-mission source totals unavailable; no values inferred.';
    mission.replaceChildren();
    if(!s)mission.textContent='Archived mission preview unavailable · inspect Quests.';
    else if(s.complete)mission.textContent='All 106 archived missions cleared (DEMO battles).';
    else mission.textContent='NEXT · '+s.name+' · Mission '+s.missionId+
      ' · 2022 original '+s.waves+' waves · Energy '+s.energy+' (reference only)';
    party.textContent=s?'CURRENT SQUAD · '+s.filled+'/6 filled slots':
      'CURRENT SQUAD · source state unavailable';
    clearLabel.textContent=s?'DEMO STORY CLEARS · '+s.cleared+'/106':
      'DEMO STORY CLEARS · unavailable (invalid source or save)';
    clearBar.hidden=!s;
    if(s){
      clearBar.value=s.cleared;
      clearBar.setAttribute('aria-valuetext',s.cleared+
        ' of 106 local DEMO story missions cleared; native enemy formations not restored');
    }else{
      clearBar.removeAttribute('value');
      clearBar.setAttribute('aria-valuetext','DEMO clear progress unavailable');
    }
    questButton.disabled=!s || s.complete || !can;
    unitsButton.disabled=!s || !can || !squadDestination();
    const message=!s?'SOURCE PREVIEW UNAVAILABLE · Open Quests for details.':
      reason || (!squadDestination()?'SQUAD EDITOR UNAVAILABLE · Use Units to inspect your squad.':
        s.complete?'STORY COMPLETE · All 106 DEMO missions cleared.':
        s.filled===0?'NO VALID SQUAD · Check owned units before battle.':'');
    hint.hidden=!message;
    if(hint.textContent!==message)hint.textContent=message;
    return s;
  }
  function go(route){
    const s=refresh();
    if(!s || !available() || (route==='quest'&&s.complete))return false;
    // A top-level Units route can retain the previous Box/Training tab.
    // CHECK SQUAD promises the native editor, with keyboard focus restored
    // to its visible label instead of the now-hidden Home button.
    if(route==='units'&&!squadDestination())return false;
    if(window.BF_homeNav?.go?.(route)!==true)return false;
    if(route==='units'){
      if(window.BFInnerScreens.setTab('squad')!==true)return false;
      const label=document.getElementById('bf-unit-tab-label');
      label.tabIndex=-1;
      label.focus({preventScroll:true});
      label.scrollIntoView({block:'center',behavior:'instant'});
    }
    return true;
  }
  questButton.addEventListener('click',()=>{if(!questButton.disabled)go('quest');});
  unitsButton.addEventListener('click',()=>{if(!unitsButton.disabled)go('units');});
  window.addEventListener('bf-route-change',event=>{
    if(event?.detail?.route==='home')refresh();
  });
  window.BFHomeBattleReadinessV420=Object.freeze({snapshot,refresh,referenceDetails});
  refresh();
})();

/* v645 measured Home fit (separate from the v420 card; presentation only).
   Sets #bf-home[data-bf-fit] to the lowest level that keeps the whole Quest
   action >=8px above the fixed footer: 0 large art, 1-3 compact art/Quest,
   4 Play moved above the squad (DOM order = visual = keyboard order). The
   icon row wraps only if its labels overflow. System text size is never
   changed; no storage, route, save or game state is touched. */
(()=>{
  'use strict';
  const h=document.getElementById('bf-home'),n=document.querySelector('.bf-navbar');
  const q=h?.querySelector('.bf-home-play button.bf-scene-featured[data-bf-goto="quest"]');
  const t=h?.querySelector('.bf-scene-toolrow'),s=h?.querySelector(':scope > .bf-scene-squad');
  const p=q?.closest('.bf-home-play');
  if(!h||!n||!q||!t||!s||!p||window.BFHomeFitV645)return;
  function fit(){
    if(!q.offsetParent)return null;
    // Remember the reading position before any trial layout changes.
    const previousLevel=Number(h.dataset.bfFit||0),readingY=scrollY;
    t.removeAttribute('data-bf-wrap');
    if(t.scrollWidth>t.clientWidth+1)t.dataset.bfWrap='1';
    // Keep focus in the Play section if a measured level requires moving it.
    const focused=p.contains(document.activeElement)?document.activeElement:null;
    let level=0,gap=0;
    for(;;){
      h.dataset.bfFit=String(level);
      if(level>3){if(p.nextElementSibling!==s)s.before(p);}
      else if(s.nextElementSibling!==p)s.after(p);
      gap=n.getBoundingClientRect().top-q.getBoundingClientRect().bottom-scrollY;
      if(gap>=8||level>3)break;
      level++;
    }
    // Trial levels can temporarily shorten the page or trigger scroll anchoring.
    // Restore the reading position only when the final fit level is unchanged.
    // Restore BEFORE focus so preventScroll remains responsible for focus itself.
    if(level===previousLevel&&scrollY!==readingY)window.scrollTo({top:readingY,behavior:'instant'});
    // Relocation can blur a descendant. Never steal focus from another control.
    if(focused?.isConnected&&p.contains(focused)&&
       (document.activeElement===document.body||document.activeElement===document.documentElement))
      focused.focus({preventScroll:true});
    return {level,gap};
  }
  addEventListener('resize',fit);
  addEventListener('bf-route-sync',fit);
  document.fonts?.ready?.then(fit);
  fit();
  window.BFHomeFitV645=Object.freeze({fit,get level(){return Number(h.dataset.bfFit||0);}});
})();
