/* HireMind AI - Shared JavaScript */

document.addEventListener('DOMContentLoaded', () => {
  initAuthPages();
  initDynamicSidebar();
  initSidebar();
  initNavbar();
  initScrollAnimations();
  initCounters();
  initTypingEffect();
  initDarkMode();
  initUploadZones();
  initFilterPills();
  initBlogActions();
  initCandidateTypeToggle();
  initSkillInput();
  initApplyJobPage();
  initProfileRole();
  initLogout();
  initPhotoUpload();
  loadProfileData();
  loadJobsFromAPI();
  loadRecruiterCandidates();
  loadATSResult();
});

/* ========== Role Management ========== */
const SIDEBAR_MENUS = {
  seeker: [
    { href: 'job-seeker-dashboard.html', icon: 'fa-home', label: 'Dashboard' },
    { href: 'job-posters.html', icon: 'fa-briefcase', label: 'Job Posters' },
    { href: 'ats-checker.html', icon: 'fa-check-double', label: 'ATS Checker' },
    { href: 'resume-builder.html', icon: 'fa-file-alt', label: 'Sample Resume Builder' },
    { href: 'about.html', icon: 'fa-info-circle', label: 'About' }
  ],
  recruiter: [
    { href: 'recruiter-dashboard.html', icon: 'fa-home', label: 'Dashboard' },
    { href: 'post-job.html', icon: 'fa-plus-circle', label: 'Post Job' },
    { href: 'review-resumes.html', icon: 'fa-users', label: 'Review Resumes' },
    { href: 'about.html', icon: 'fa-info-circle', label: 'About' }
  ]
};

function getUserRole() {
  return localStorage.getItem('hiremind-role') ||
         document.body.getAttribute('data-role') ||
         'seeker';
}

function getDashboardPath(role) {
  return role === 'recruiter' ? 'recruiter-dashboard.html' : 'job-seeker-dashboard.html';
}

function initDynamicSidebar() {
  const menu = document.getElementById('sidebarMenu');
  if (!menu) return;

  const role = getUserRole();
  const items = SIDEBAR_MENUS[role] || SIDEBAR_MENUS.seeker;
  const currentPage = window.location.pathname.split('/').pop();

  menu.innerHTML = items.map(item => {
    const active = currentPage === item.href ? ' active' : '';
    return `<li class="sidebar-item"><a href="${item.href}" class="sidebar-link${active}"><i class="fas ${item.icon}"></i> ${item.label}</a></li>`;
  }).join('');

  const brand = document.querySelector('.navbar-brand-custom');
  if (brand && !brand.getAttribute('data-fixed')) {
    brand.setAttribute('href', getDashboardPath(role));
  }
}

/* ========== Auth Pages ========== */
function initAuthPages() {
  const params = new URLSearchParams(window.location.search);
  const urlRole = params.get('role');

  if (urlRole) {
    localStorage.setItem('hiremind-role', urlRole);
  }

  if (document.getElementById('roleToggle')) {
    const role = urlRole || localStorage.getItem('hiremind-role') || 'seeker';
    document.querySelectorAll('.role-toggle-btn').forEach(btn => {
      if (btn.getAttribute('data-role') === role) btn.classList.add('active');
      else btn.classList.remove('active');

      btn.addEventListener('click', () => {
        document.querySelectorAll('.role-toggle-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const r = btn.getAttribute('data-role');
        localStorage.setItem('hiremind-role', r);
        updateSignupLink(r);
      });
    });
    updateSignupLink(role);
  }

  if (document.getElementById('roleBadge')) {
    const role = urlRole || 'seeker';
    localStorage.setItem('hiremind-role', role);
    updateSignupPage(role);
  }
}

function updateSignupLink(role) {
  const link = document.getElementById('signupLink');
  if (link) link.href = `signup.html?role=${role}`;
}

function updateSignupPage(role) {
  const badge = document.getElementById('roleBadge');
  const subtitle = document.getElementById('signupSubtitle');
  const loginLink = document.getElementById('loginLink');
  const recruiterFields = document.querySelectorAll('.recruiter-field');

  if (role === 'recruiter') {
    badge.innerHTML = '<i class="fas fa-user-tie"></i> Recruiter Account';
    subtitle.textContent = 'Join HireMind AI as a Recruiter';
    recruiterFields.forEach(f => f.style.display = 'block');
  } else {
    badge.innerHTML = '<i class="fas fa-user-graduate"></i> Job Seeker Account';
    subtitle.textContent = 'Join HireMind AI as a Job Seeker';
    recruiterFields.forEach(f => f.style.display = 'none');
  }

  if (loginLink) loginLink.href = `login.html?role=${role}`;
}

function handleLogin(e) {
  e.preventDefault();
  if (!window.API) {
    window.location.href = getDashboardPath(localStorage.getItem('hiremind-role') || 'seeker');
    return;
  }
  const form = e.target;
  const email = form.querySelector('[type=email]').value.trim();
  const password = form.querySelector('[type=password]').value;
  const btn = form.querySelector('[type=submit]');
  btn.disabled = true;
  API.login(email, password)
    .then(data => { window.location.href = getDashboardPath(data.user.role); })
    .catch(err => { alert(err.message); btn.disabled = false; });
}

async function handleSignup(e) {
  e.preventDefault();
  if (!window.API) {
    window.location.href = getDashboardPath(localStorage.getItem('hiremind-role') || 'seeker');
    return;
  }
  const form = e.target;
  const role = new URLSearchParams(window.location.search).get('role') || localStorage.getItem('hiremind-role') || 'seeker';
  const inputs = form.querySelectorAll('input');
  const payload = {
    role,
    full_name: inputs[0]?.value?.trim(),
    email: inputs[1]?.value?.trim(),
    phone: inputs[2]?.value?.trim(),
    location: inputs[3]?.value?.trim(),
    password: inputs[inputs.length - 2]?.value,
  };
  if (role === 'recruiter') {
    payload.company_name = inputs[4]?.value?.trim();
    payload.designation = inputs[5]?.value?.trim();
  }
  const btn = form.querySelector('[type=submit]');
  btn.disabled = true;
  try {
    const data = await API.register(payload);
    window.location.href = getDashboardPath(data.user.role);
  } catch (err) {
    alert(err.message);
    btn.disabled = false;
  }
}

async function handlePostJob(e) {
  e.preventDefault();
  const form = e.target;
  if (!window.API || !API.getToken()) {
    alert('Please login as a recruiter first.');
    window.location.href = 'login.html?role=recruiter';
    return;
  }
  const fields = form.querySelectorAll('input, select, textarea');
  const getVal = (idx) => fields[idx]?.value?.trim() || '';
  const payload = {
    company_name: getVal(0),
    job_title: getVal(1),
    experience_level: getVal(2),
    experience_required: getVal(3),
    location: getVal(4),
    salary_range: getVal(5),
    required_skills: getVal(6),
    description: getVal(7),
  };
  try {
    await API.postJob(payload);
    alert('Job posted successfully! It is now visible on Job Posters.');
    window.location.href = 'job-posters.html';
  } catch (err) {
    alert(err.message);
  }
}

function initApplyJobPage() {
  const jobTitle = document.getElementById('appliedJobTitle');
  if (!jobTitle) return;
  const job = new URLSearchParams(window.location.search).get('job');
  if (job) jobTitle.textContent = decodeURIComponent(job.replace(/\+/g, ' '));

  const uploadJob = document.getElementById('uploadJobTitle');
  if (uploadJob && job) uploadJob.textContent = decodeURIComponent(job.replace(/\+/g, ' '));
}

function initProfileRole() {
  const role = getUserRole();
  const roleLabel = document.getElementById('profileRoleLabel');
  const roleBadge = document.getElementById('profileRoleBadge');
  const seekerStats = document.getElementById('seekerStats');
  const recruiterStats = document.getElementById('recruiterStats');
  const seekerInfo = document.getElementById('seekerInfo');
  const recruiterInfo = document.getElementById('recruiterInfo');

  if (role === 'recruiter') {
    if (roleLabel) roleLabel.textContent = 'Recruiter';
    if (roleBadge) roleBadge.textContent = 'HR Manager';
    if (seekerStats) seekerStats.style.display = 'none';
    if (recruiterStats) recruiterStats.style.display = '';
    if (seekerInfo) seekerInfo.style.display = 'none';
    if (recruiterInfo) recruiterInfo.style.display = '';
  }
}

/* ========== Sidebar Toggle ========== */
function initSidebar() {
  const toggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebarOverlay');

  if (toggle && sidebar) {
    toggle.addEventListener('click', () => {
      sidebar.classList.toggle('open');
      overlay?.classList.toggle('show');
    });
  }

  if (overlay && sidebar) {
    overlay.addEventListener('click', () => {
      sidebar.classList.remove('open');
      overlay.classList.remove('show');
    });
  }
}

/* ========== Navbar Mobile Toggle ========== */
function initNavbar() {
  const navToggle = document.getElementById('navToggle');
  const navMenu = document.getElementById('navMenu');

  if (navToggle && navMenu) {
    navToggle.addEventListener('click', () => {
      navMenu.classList.toggle('open');
    });
  }

  const currentPage = window.location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-link-custom').forEach(link => {
    const href = link.getAttribute('href');
    if (href && href.includes(currentPage)) {
      link.classList.add('active');
    }
  });

  document.querySelectorAll('.sidebar-link').forEach(link => {
    const href = link.getAttribute('href');
    if (href && href.includes(currentPage)) {
      link.classList.add('active');
    }
  });
}

/* ========== Scroll Animations ========== */
function initScrollAnimations() {
  const elements = document.querySelectorAll('.fade-in-up');
  if (!elements.length) return;

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry, index) => {
        if (entry.isIntersecting) {
          setTimeout(() => {
            entry.target.classList.add('visible');
          }, index * 100);
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.1, rootMargin: '0px 0px -50px 0px' }
  );

  elements.forEach(el => observer.observe(el));
}

/* ========== Counter Animation ========== */
function initCounters() {
  const counters = document.querySelectorAll('[data-counter]');
  if (!counters.length) return;

  const animateCounter = (el) => {
    const target = parseInt(el.getAttribute('data-counter'), 10);
    const suffix = el.getAttribute('data-suffix') || '';
    const prefix = el.getAttribute('data-prefix') || '';
    const duration = 2000;
    const start = performance.now();

    const update = (now) => {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      const current = Math.floor(eased * target);
      el.textContent = prefix + current.toLocaleString() + suffix;
      if (progress < 1) requestAnimationFrame(update);
    };

    requestAnimationFrame(update);
  };

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          animateCounter(entry.target);
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.5 }
  );

  counters.forEach(counter => observer.observe(counter));
}

/* ========== Typing Effect ========== */
function initTypingEffect() {
  const el = document.getElementById('typingText');
  if (!el) return;

  const phrases = [
    'AI Intelligence',
    'Smart Recruitment',
    'Career Growth',
    'Skill Development'
  ];
  let phraseIndex = 0;
  let charIndex = 0;
  let isDeleting = false;

  function type() {
    const current = phrases[phraseIndex];
    if (isDeleting) {
      el.textContent = current.substring(0, charIndex - 1);
      charIndex--;
    } else {
      el.textContent = current.substring(0, charIndex + 1);
      charIndex++;
    }

    let delay = isDeleting ? 50 : 100;

    if (!isDeleting && charIndex === current.length) {
      delay = 2000;
      isDeleting = true;
    } else if (isDeleting && charIndex === 0) {
      isDeleting = false;
      phraseIndex = (phraseIndex + 1) % phrases.length;
      delay = 500;
    }

    setTimeout(type, delay);
  }

  type();
}

/* ========== Dark Mode ========== */
function initDarkMode() {
  const saved = localStorage.getItem('hiremind-theme');
  if (saved === 'dark') {
    document.body.classList.add('dark-mode');
  }

  document.querySelectorAll('.theme-option').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.theme-option').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const theme = btn.getAttribute('data-theme');
      if (theme === 'dark') {
        document.body.classList.add('dark-mode');
        localStorage.setItem('hiremind-theme', 'dark');
      } else {
        document.body.classList.remove('dark-mode');
        localStorage.setItem('hiremind-theme', 'light');
      }
    });
  });

  const activeTheme = saved === 'dark' ? 'dark' : 'light';
  document.querySelector(`.theme-option[data-theme="${activeTheme}"]`)?.classList.add('active');
}

/* ========== Upload Zones ========== */
function initUploadZones() {
  document.querySelectorAll('.upload-zone').forEach(zone => {
    const input = zone.querySelector('input[type="file"]');
    const statusEl = zone.closest('.glass-card')?.querySelector('.upload-status') ||
                     document.getElementById('uploadStatus');

    zone.addEventListener('click', () => input?.click());

    zone.addEventListener('dragover', (e) => {
      e.preventDefault();
      zone.classList.add('dragover');
    });

    zone.addEventListener('dragleave', () => {
      zone.classList.remove('dragover');
    });

    zone.addEventListener('drop', (e) => {
      e.preventDefault();
      zone.classList.remove('dragover');
      if (e.dataTransfer.files.length && input) {
        input.files = e.dataTransfer.files;
        handleFileUpload(e.dataTransfer.files[0], statusEl);
      }
    });

    if (input) {
      input.addEventListener('change', () => {
        if (input.files.length) {
          handleFileUpload(input.files[0], statusEl);
        }
      });
    }
  });
}

function handleFileUpload(file, statusEl) {
  const allowed = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
  const nameEl = document.getElementById('uploadedFileName');

  if (nameEl) nameEl.textContent = file.name;

  if (statusEl) {
    statusEl.style.display = 'flex';
    const isValid = allowed.includes(file.type) || file.name.endsWith('.pdf') || file.name.endsWith('.docx');
    statusEl.innerHTML = isValid
      ? `<i class="fas fa-check-circle"></i><span><strong>${file.name}</strong> uploaded successfully</span>`
      : `<i class="fas fa-exclamation-circle" style="color: var(--danger)"></i><span>Please upload PDF or DOCX only</span>`;
  }
}

/* ========== Filter Pills ========== */
function initFilterPills() {
  document.querySelectorAll('.filter-pills').forEach(container => {
    container.querySelectorAll('.filter-pill').forEach(pill => {
      pill.addEventListener('click', () => {
        container.querySelectorAll('.filter-pill').forEach(p => p.classList.remove('active'));
        pill.classList.add('active');
        const filter = pill.getAttribute('data-filter');
        filterJobCards(filter);
      });
    });
  });
}

function filterJobCards(filter) {
  document.querySelectorAll('.job-card-item').forEach(card => {
    if (filter === 'all') {
      card.style.display = '';
    } else {
      const type = card.getAttribute('data-type');
      card.style.display = type === filter ? '' : 'none';
    }
  });
}

/* ========== Job Search ========== */
function initJobSearch() {
  const roleSearch = document.getElementById('searchRole');
  const skillSearch = document.getElementById('searchSkill');
  const locationSearch = document.getElementById('searchLocation');

  [roleSearch, skillSearch, locationSearch].forEach(input => {
    input?.addEventListener('input', () => {
      const role = roleSearch?.value.toLowerCase() || '';
      const skill = skillSearch?.value.toLowerCase() || '';
      const location = locationSearch?.value.toLowerCase() || '';

      document.querySelectorAll('.job-card-item').forEach(card => {
        const cardRole = card.getAttribute('data-role')?.toLowerCase() || '';
        const cardSkills = card.getAttribute('data-skills')?.toLowerCase() || '';
        const cardLocation = card.getAttribute('data-location')?.toLowerCase() || '';

        const matchRole = !role || cardRole.includes(role);
        const matchSkill = !skill || cardSkills.includes(skill);
        const matchLocation = !location || cardLocation.includes(location);

        card.style.display = matchRole && matchSkill && matchLocation ? '' : 'none';
      });
    });
  });
}

/* ========== Blog Actions ========== */
function initBlogActions() {
  document.querySelectorAll('.blog-action-btn.like-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      btn.classList.toggle('liked');
      const countEl = btn.querySelector('.count');
      if (countEl) {
        let count = parseInt(countEl.textContent, 10);
        countEl.textContent = btn.classList.contains('liked') ? count + 1 : count - 1;
      }
    });
  });

  document.querySelectorAll('.blog-action-btn.share-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      if (navigator.share) {
        navigator.share({ title: 'HireMind AI Blog', url: window.location.href });
      } else {
        navigator.clipboard?.writeText(window.location.href);
        alert('Link copied to clipboard!');
      }
    });
  });
}

/* ========== Candidate Type Toggle (Edit Profile) ========== */
function initCandidateTypeToggle() {
  const select = document.getElementById('candidateType');
  if (!select) return;

  const showFields = () => {
    document.querySelectorAll('.dynamic-field').forEach(f => f.style.display = 'none');
    const type = select.value;
    document.querySelectorAll(`.field-${type}`).forEach(f => f.style.display = 'block');
  };

  select.addEventListener('change', showFields);
  showFields();
}

/* ========== Skill Input ========== */
function initSkillInput() {
  const input = document.getElementById('skillInput');
  const container = document.getElementById('skillsContainer');
  if (!input || !container) return;

  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && input.value.trim()) {
      e.preventDefault();
      const badge = document.createElement('span');
      badge.className = 'skill-badge';
      badge.innerHTML = `${input.value.trim()} <i class="fas fa-times ms-1" style="cursor:pointer;font-size:0.7rem"></i>`;
      badge.querySelector('i').addEventListener('click', () => badge.remove());
      container.appendChild(badge);
      input.value = '';
    }
  });
}

/* ========== ATS Score Animation ========== */
function animateATSScore(score) {
  const meter = document.querySelector('.score-meter-fill');
  const scoreEl = document.querySelector('.score-value .number');
  const circumference = 2 * Math.PI * 80;

  if (meter) {
    const offset = circumference - (score / 100) * circumference;
    meter.style.strokeDasharray = circumference;
    meter.style.strokeDashoffset = offset;
  }

  if (scoreEl) {
    let current = 0;
    const interval = setInterval(() => {
      current += 1;
      scoreEl.textContent = current;
      if (current >= score) clearInterval(interval);
    }, 20);
  }

  document.querySelectorAll('.progress-bar-custom').forEach(bar => {
    const width = bar.getAttribute('data-width');
    if (width) setTimeout(() => { bar.style.width = width + '%'; }, 300);
  });

  document.querySelectorAll('.bar-fill').forEach(bar => {
    const height = bar.getAttribute('data-height');
    if (height) setTimeout(() => { bar.style.height = height + '%'; }, 300);
  });
}

/* ========== Resume Builder Preview ========== */
function generateResumePreview() {
  const fields = {
    name: document.getElementById('resumeName')?.value || 'Your Name',
    contact: document.getElementById('resumeContact')?.value || '',
    education: document.getElementById('resumeEducation')?.value || '',
    experience: document.getElementById('resumeExperience')?.value || '',
    projects: document.getElementById('resumeProjects')?.value || '',
    skills: document.getElementById('resumeSkills')?.value || '',
    certifications: document.getElementById('resumeCertifications')?.value || ''
  };

  const preview = document.getElementById('resumePreview');
  if (!preview) return;

  preview.innerHTML = `
    <h2 style="text-align:center;color:var(--accent-primary);margin-bottom:0.25rem">${fields.name}</h2>
    <p style="text-align:center;color:var(--text-secondary);font-size:0.85rem;margin-bottom:1.5rem">${fields.contact}</p>
    ${fields.education ? `<div class="section"><div class="section-title">Education</div><p style="font-size:0.85rem;white-space:pre-line">${fields.education}</p></div>` : ''}
    ${fields.experience ? `<div class="section"><div class="section-title">Experience</div><p style="font-size:0.85rem;white-space:pre-line">${fields.experience}</p></div>` : ''}
    ${fields.projects ? `<div class="section"><div class="section-title">Projects</div><p style="font-size:0.85rem;white-space:pre-line">${fields.projects}</p></div>` : ''}
    ${fields.skills ? `<div class="section"><div class="section-title">Skills</div><p style="font-size:0.85rem">${fields.skills.split(',').map(s => `<span class="skill-badge">${s.trim()}</span>`).join('')}</p></div>` : ''}
    ${fields.certifications ? `<div class="section"><div class="section-title">Certifications</div><p style="font-size:0.85rem;white-space:pre-line">${fields.certifications}</p></div>` : ''}
  `;
}

/* ========== API Integration ========== */
function initLogout() {
  document.querySelectorAll('a.logout').forEach(link => {
    link.addEventListener('click', e => {
      e.preventDefault();
      if (window.API) API.logout();
      else window.location.href = link.getAttribute('href') || '../index.html';
    });
  });
}

function getSkillsFromContainer() {
  const badges = document.querySelectorAll('#skillsContainer .skill-badge');
  return Array.from(badges).map(b => b.textContent.replace('×', '').trim()).filter(Boolean);
}

async function loadProfileData() {
  if (!window.API || !API.getToken() || !document.querySelector('.profile-header')) return;
  try {
    const { user, stats, resume } = await API.getProfile();
    localStorage.setItem('hiremind-role', user.role);
    localStorage.setItem('hiremind-user', JSON.stringify(user));

    const nameEl = document.querySelector('.profile-info h3');
    const emailEl = document.querySelector('.profile-info p');
    if (nameEl) nameEl.textContent = user.full_name;
    if (emailEl) emailEl.innerHTML = `<i class="fas fa-envelope me-2"></i>${user.email}`;

    const avatar = document.querySelector('.profile-avatar');
    if (avatar && user.profile_photo) {
      avatar.innerHTML = `<img src="${API.photoUrl(user.profile_photo)}" alt="Profile">`;
    } else if (avatar) {
      avatar.textContent = (user.full_name || 'U').split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase();
    }

    if (user.role === 'seeker' && stats) {
      const statNums = document.querySelectorAll('#seekerStats .stat-number');
      if (statNums[0]) statNums[0].textContent = (stats.latest_ats_score || 0) + '%';
      if (statNums[1]) statNums[1].textContent = stats.total_applications || 0;
      if (statNums[2]) statNums[2].textContent = stats.recommended_jobs || 0;
    }
    if (user.role === 'recruiter' && stats) {
      document.getElementById('seekerStats')?.style && (document.getElementById('seekerStats').style.display = 'none');
      document.getElementById('recruiterStats')?.style && (document.getElementById('recruiterStats').style.display = '');
      initProfileRole();
    }

    const skillsWrap = document.querySelector('.col-12 .glass-card .skill-badge')?.parentElement;
    if (skillsWrap && user.skills?.length) {
      skillsWrap.innerHTML = '<h5 class="mb-3">Skills</h5>' +
        user.skills.map(s => `<span class="skill-badge">${s}</span>`).join('');
    }
  } catch (err) {
    console.warn('Profile load:', err.message);
  }
}

async function loadJobsFromAPI() {
  const container = document.getElementById('jobsContainer');
  if (!container || !window.API) return;
  try {
    const { jobs } = await API.getJobs();
    if (!jobs?.length) return;
    container.innerHTML = jobs.map(job => {
      const initial = (job.company_name || 'C')[0].toUpperCase();
      const skills = (job.required_skills || []).join(' ').toLowerCase();
      return `
        <div class="col-md-6 col-lg-4 job-card-item fade-in-up visible" data-type="${job.job_type}" data-role="${job.job_title}" data-skills="${skills}" data-location="${job.location.toLowerCase()}">
          <div class="glass-card job-card">
            <div class="job-card-header">
              <div class="company-logo">${initial}</div>
              <div>
                <div class="job-role">${job.job_title}</div>
                <div class="company-name">${job.company_name}</div>
              </div>
            </div>
            <div class="job-meta">
              <span class="job-meta-item"><i class="fas fa-briefcase"></i> ${job.experience_required || job.experience_level}</span>
              <span class="job-meta-item"><i class="fas fa-map-marker-alt"></i> ${job.location}</span>
            </div>
            <div class="job-salary">${job.salary_range || 'Competitive'}</div>
            <div class="job-card-footer">
              <a href="apply-job.html?job=${encodeURIComponent(job.job_title)}&job_id=${job.id}" class="btn-primary-custom w-100 justify-content-center">Apply Now</a>
            </div>
          </div>
        </div>`;
    }).join('');
    initJobSearch();
  } catch (err) {
    console.warn('Jobs load:', err.message);
  }
}

async function loadRecruiterCandidates() {
  const tbody = document.querySelector('#candidateTable tbody');
  if (!tbody || !window.API || !API.getToken()) return;
  try {
    const sort = document.getElementById('sortFilter')?.value || 'ats-desc';
    const jobId = document.getElementById('jobFilter')?.value;
    const { candidates } = await API.getRecruiterCandidates(
      jobId && jobId !== 'all' ? jobId : null, sort
    );
    if (!candidates?.length) return;

    tbody.innerHTML = candidates.map((c, i) => {
      const rankClass = i === 0 ? ' rank-1' : i === 1 ? ' rank-2' : i === 2 ? ' rank-3' : '';
      const scoreClass = c.ats_score >= 80 ? 'score-high' : c.ats_score >= 60 ? 'score-mid' : 'score-low';
      const statusClass = c.status === 'shortlisted' ? 'status-success' : 'status-pending';
      const matched = (c.matched_skills || []).map(s => `<span class="keyword-tag keyword-matched">${s}</span>`).join('');
      const missing = (c.missing_skills || []).map(s => `<span class="keyword-tag keyword-missing">${s}</span>`).join('');
      return `<tr data-ats="${c.ats_score}" data-skill="${c.skill_fit_score}">
        <td><span class="rank-badge${rankClass}">${c.rank || i + 1}</span></td>
        <td><div class="candidate-cell"><div class="candidate-avatar">${c.candidate_initials || 'NA'}</div>
          <div><strong>${c.full_name}</strong><br><small class="text-muted">${c.email}</small></div></div></td>
        <td>${c.job_title || ''}</td>
        <td><span class="score-badge ${scoreClass}">${c.ats_score}%</span></td>
        <td><div class="mini-progress"><div class="mini-progress-bar" style="width:${c.skill_fit_score}%"></div></div><small>${c.skill_fit_score}%</small></td>
        <td>${matched}</td><td>${missing}</td>
        <td><span class="status-badge ${statusClass}">${c.status.replace('_', ' ')}</span></td>
        <td><button class="btn-table-action"><i class="fas fa-eye"></i> View</button></td>
      </tr>`;
    }).join('');
  } catch (err) {
    console.warn('Candidates load:', err.message);
  }
}

function initPhotoUpload() {
  const input = document.getElementById('photoUpload');
  if (!input || !window.API) return;
  input.addEventListener('change', async () => {
    if (!input.files?.length) return;
    try {
      const res = await API.uploadPhoto(input.files[0]);
      const avatar = document.querySelector('.profile-avatar');
      if (avatar) avatar.innerHTML = `<img src="${API.photoUrl(res.profile_photo)}" alt="Profile">`;
      alert('Profile photo updated!');
    } catch (err) {
      alert(err.message);
    }
  });
}

/* ========== Form Handlers (API-connected) ========== */
async function handleApplyForm(e) {
  e.preventDefault();
  const params = new URLSearchParams(window.location.search);
  const jobId = params.get('job_id');
  const job = params.get('job') || '';
  const form = e.target;
  const inputs = form.querySelectorAll('input');
  const payload = {
    job_id: parseInt(jobId, 10),
    full_name: inputs[0]?.value,
    email: inputs[1]?.value,
    phone: inputs[2]?.value,
    location: inputs[3]?.value,
  };

  if (window.API && API.getToken() && jobId) {
    try {
      await API.applyJob(payload);
    } catch (err) {
      if (!err.message.includes('Already applied')) alert(err.message);
    }
  }
  window.location.href = `resume-upload.html?job=${encodeURIComponent(job)}&job_id=${jobId || ''}`;
}

async function handleAnalyzeResume() {
  const params = new URLSearchParams(window.location.search);
  const jobId = params.get('job_id');
  const fileInput = document.querySelector('.upload-zone input[type=file]');
  if (window.API && API.getToken() && fileInput?.files?.length) {
    try {
      await API.uploadResume(fileInput.files[0]);
    } catch (err) {
      console.warn(err.message);
    }
  }
  const job = params.get('job') || '';
  window.location.href = `ats-result.html?job=${encodeURIComponent(job)}&job_id=${jobId || ''}`;
}

async function handleATSSubmit(e) {
    e.preventDefault();

    if (!window.API || !API.getToken()) {
        window.location.href = 'ats-result.html';
        return;
    }

    const form = e.target;
    const jd = form.querySelector('textarea')?.value || '';
    const fileInput = form.querySelector('input[type=file]');

    if (!fileInput || fileInput.files.length === 0) {
        alert("Please select a resume.");
        return;
    }

    const file = fileInput.files[0];

    try {

        // Upload Resume
        await API.uploadResume(file);

        alert("Resume uploaded successfully!");

        // Analyze ATS
        const fd = new FormData();
        fd.append("resume", file);
        fd.append("job_description", jd);

        const jobId = new URLSearchParams(window.location.search).get("job_id");
        if (jobId) fd.append("job_id", jobId);

        const { analysis } = await API.analyzeATS(fd);

        sessionStorage.setItem(
            "hiremind-last-ats",
            JSON.stringify(analysis)
        );

        window.location.href = "ats-result.html";

    } catch (err) {
        alert(err.message);
    }
}

async function handleSkillGapSubmit(e) {
  e.preventDefault();
  const textareas = document.querySelectorAll('#skillGapResults')?.length
    ? document.querySelectorAll('textarea')
    : document.querySelectorAll('form textarea');
  const resumeSkills = textareas[0]?.value || '';
  const jobSkills = textareas[1]?.value || '';
  if (window.API && API.getToken()) {
    try {
      const result = await API.skillGap(resumeSkills, jobSkills);
      sessionStorage.setItem('hiremind-skill-gap', JSON.stringify(result));
      renderSkillGapResults(result);
    } catch (err) {
      alert(err.message);
    }
  }
  document.getElementById('skillGapResults')?.scrollIntoView({ behavior: 'smooth' });
}

function renderSkillGapResults(result) {
  if (!result) return;
  const foundEl = document.querySelector('#skillGapResults .col-lg-4:nth-child(1) .glass-card');
  if (foundEl && result.skills_found) {
    foundEl.querySelector('div:last-child') || foundEl;
    const tags = result.skills_found.map(s => `<span class="keyword-tag keyword-matched">${s}</span>`).join('');
    const h5 = foundEl.querySelector('h5');
    foundEl.innerHTML = h5.outerHTML + tags;
  }
}

async function handleSaveProfile(e) {
  e.preventDefault();
  if (!window.API || !API.getToken()) {
    window.location.href = 'profile.html';
    return;
  }
  const form = e.target;
  const inputs = form.querySelectorAll('input, select');
  const payload = {
    full_name: inputs[0]?.value,
    email: inputs[1]?.value,
    phone: inputs[2]?.value,
    candidate_type: inputs[3]?.value,
    experience_years: parseInt(inputs[4]?.value, 10) || null,
    designation: inputs[5]?.value,
    qualification: inputs[6]?.value,
    institute: inputs[7]?.value,
    linkedin_url: inputs[8]?.value,
    github_url: inputs[9]?.value,
    portfolio_url: inputs[10]?.value,
    skills: getSkillsFromContainer(),
  };
  try {
    await API.updateProfile(payload);
    alert('Profile saved successfully!');
    window.location.href = 'profile.html';
  } catch (err) {
    alert(err.message);
  }
}

function loadATSResult() {
  const raw = sessionStorage.getItem('hiremind-last-ats');
  if (!raw) return;
  try {
    const analysis = JSON.parse(raw);
    animateATSScore(analysis.ats_score);
    const scoreEl = document.querySelector('.score-value .number');
    if (scoreEl) scoreEl.textContent = analysis.ats_score;
    document.querySelectorAll('.progress-bar-custom').forEach(bar => {
      const key = bar.closest('.mb-3')?.querySelector('.progress-label span:last-child');
      if (key) bar.setAttribute('data-width', parseInt(key.textContent));
    });
  } catch (_) {}
}

async function sortCandidates() {
  await loadRecruiterCandidates();
}

function handleGenerateResume(e) {
  e.preventDefault();
  generateResumePreview();
  document.getElementById('previewSection')?.scrollIntoView({ behavior: 'smooth' });
}

/* Run page-specific inits on load */
if (document.getElementById('searchRole')) initJobSearch();
if (document.querySelector('.score-meter-fill')) {
  setTimeout(() => animateATSScore(78), 500);
}
