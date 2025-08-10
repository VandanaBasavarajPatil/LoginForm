// Personality Assessment - adaptive per user
(function(){
  const progressText = document.getElementById('progressText');
  const progressBar = document.getElementById('progressBar');
  const questionText = document.getElementById('questionText');
  const optionsContainer = document.getElementById('options');
  const btnNext = document.getElementById('btnNext');
  const btnBack = document.getElementById('btnBack');

  const userDataRaw = localStorage.getItem('userData');
  let userData = {};
  try { userData = JSON.parse(userDataRaw || '{}'); } catch {}

  // Dynamic pool seeded using profile traits (skills, interests, experience)
  const baseQuestions = [
    'I prefer working in a team rather than alone',
    'I enjoy taking the lead on projects',
    'I make decisions based on data rather than intuition',
    'I stay calm and focused under tight deadlines',
    'I am comfortable learning new tools quickly'
  ];

  // Role/category-specific banks
  const categoryQuestions = {
    frontend: [
      'I enjoy translating designs into responsive user interfaces',
      'I pay attention to accessibility and performance in UI work',
      'I prefer iterating based on user feedback and analytics'
    ],
    backend: [
      'I like optimizing APIs and database queries for performance',
      'I enjoy designing scalable service architectures',
      'I prefer consistency and reliability over rapid change'
    ],
    data: [
      'I rely on data exploration before forming conclusions',
      'I am comfortable communicating statistical insights',
      'I enjoy building predictive models to solve problems'
    ],
    devops: [
      'I like automating repetitive tasks and deployments',
      'I value observability and monitoring in production systems',
      'I proactively improve reliability and incident response'
    ],
    design: [
      'I enjoy crafting intuitive user experiences',
      'I am energized by visual polish and design systems',
      'I iterate quickly using prototypes and user tests'
    ],
    product: [
      'I enjoy defining scope and aligning stakeholders',
      'I balance user value with technical constraints',
      'I make roadmap decisions with clear success metrics'
    ],
    qa: [
      'I enjoy finding edge cases others might miss',
      'I value repeatable, automated test coverage',
      'I advocate for quality even under time pressure'
    ]
  };

  // Keyword mapping for category inference
  const categoryKeywords = {
    frontend: ['react','vue','angular','html','css','typescript','frontend','ui','ux','javascript'],
    backend: ['node','express','django','spring','java','c#','go','python','api','microservices','backend'],
    data: ['data','pandas','numpy','sql','ml','machine learning','analytics','python','statistics'],
    devops: ['devops','docker','kubernetes','aws','azure','gcp','terraform','cicd','jenkins','monitoring'],
    design: ['design','figma','ux','ui','prototype','illustrator','photoshop','wireframe'],
    product: ['product','pm','roadmap','stakeholder','metrics','experiments','a/b','user research'],
    qa: ['qa','testing','selenium','cypress','jest','automation','quality']
  };

  const skills = (userData.skills || []).map(s => (s||'').toLowerCase());
  const exp = (userData.experienceLevel || '').toLowerCase();
  const interestsText = ((userData.careerInterests || '') + ' ' + (userData.educationBackground || '')).toLowerCase();

  function scoreCategory(cat){
    const keys = categoryKeywords[cat] || [];
    let score = 0;
    for (const k of keys){
      if (skills.includes(k)) score += 2;
      if (interestsText.includes(k)) score += 1;
    }
    if (['advanced','expert'].includes(exp)) score += 1; // slight leadership/experience bump
    return score;
  }

  const ranked = Object.keys(categoryQuestions)
    .map(cat => ({ cat, s: scoreCategory(cat) }))
    .sort((a,b)=>b.s-a.s);

  const topCats = ranked.filter(r => r.s>0).slice(0,2).map(r=>r.cat);

  let pool = [...baseQuestions];
  if (topCats.length === 0){
    // fallback: use product + base for generic users
    pool = pool.concat(categoryQuestions.product);
  } else {
    pool = pool.concat(categoryQuestions[topCats[0]]);
    if (topCats[1]) pool = pool.concat(categoryQuestions[topCats[1]]);
  }

  // Deterministic shuffle per user for "different questions for different person"
  const seed = (userData.email || 'seed')
    .split('').reduce((a,c)=>((a<<5)-a)+c.charCodeAt(0), 0);
  function seededRandomFactory(s){
    let x = s >>> 0;
    return function(){
      // xorshift32
      x ^= x << 13; x ^= x >>> 17; x ^= x << 5;
      return ((x>>>0) / 4294967295);
    };
  }
  const rnd = seededRandomFactory(seed);
  pool = pool
    .map(q => ({ q, r: rnd() }))
    .sort((a,b)=>a.r-b.r)
    .map(o => o.q)
    .slice(0,5);

  const likert = [
    'Strongly Disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly Agree'
  ];

  let idx = 0;
  const answers = [];

  function render(){
    progressText.textContent = `Question ${idx+1} of ${pool.length}`;
    progressBar.style.width = `${((idx)/pool.length)*100}%`;
    questionText.textContent = pool[idx];
    optionsContainer.innerHTML = '';
    likert.forEach((label, i)=>{
      const id = `opt_${idx}_${i}`;
      const row = document.createElement('label');
      row.className = 'quiz-option';
      row.innerHTML = `<input type="radio" name="q${idx}" id="${id}" value="${i}"><span>${label}</span>`;
      optionsContainer.appendChild(row);
    });
    btnBack.disabled = idx === 0;
    btnNext.textContent = idx === pool.length-1 ? 'Finish' : 'Next';
  }

  function getSelected(){
    const sel = optionsContainer.querySelector('input[type=radio]:checked');
    return sel ? Number(sel.value) : null;
  }

  btnNext.addEventListener('click', ()=>{
    const v = getSelected();
    if (v === null) { alert('Please select an option'); return; }
    answers[idx] = v;
    if (idx < pool.length - 1){ idx += 1; render(); }
    else {
      // Save locally; could POST to backend later
      localStorage.setItem('quizAnswers', JSON.stringify({ questions: pool, answers }));
      window.location.href = 'build-profile.html';
    }
  });

  btnBack.addEventListener('click', ()=>{
    if (idx > 0){ idx -= 1; render(); }
  });

  render();
})();


