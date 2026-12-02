// SRMIST Kattankulathur Admissions & Counseling Bot - Frontend Logic

document.addEventListener('DOMContentLoaded', () => {
  // Elements
  const messagesContainer = document.getElementById('messages-container');
  const chatTextarea = document.getElementById('chat-textarea');
  const sendBtn = document.getElementById('send-message-btn');
  const clearChatBtn = document.getElementById('clear-chat-btn');
  const actionChipsContainer = document.getElementById('action-chips-container');
  const voiceBtn = document.getElementById('voice-input-btn');
  const themeToggleBtn = document.getElementById('theme-toggle-btn');
  const themeIcon = document.getElementById('theme-icon');

  // Modals & triggers
  const feeCalculatorModal = document.getElementById('fee-calculator-modal');
  const coursesCatalogModal = document.getElementById('courses-catalog-modal');
  const examTrackerModal = document.getElementById('exam-tracker-modal');
  const settingsModal = document.getElementById('settings-modal');

  const openFeeCalcBtn = document.getElementById('open-fee-calculator-btn');
  const openExamTrackerBtn = document.getElementById('open-exam-tracker-btn');
  const openCoursesCatalogBtn = document.getElementById('open-courses-catalog-btn');
  const openScholarshipBtn = document.getElementById('open-scholarship-btn');
  const openSettingsBtn = document.getElementById('open-settings-btn');

  // Calculator inputs
  const calcCourseSelect = document.getElementById('calc-course-select');
  const calcHostelSelect = document.getElementById('calc-hostel-select');
  const calcScholarshipSelect = document.getElementById('calc-scholarship-select');
  const askCalculatedFeeBtn = document.getElementById('ask-calculated-fee-btn');

  // Settings inputs
  const geminiApiKeyInput = document.getElementById('gemini-api-key-input');
  const saveSettingsBtn = document.getElementById('save-settings-btn');

  // State
  let chatHistory = [];
  let allCourses = [];
  let allExams = [];
  let isSending = false;
  let recognition = null;

  // Initialize Theme
  const savedTheme = localStorage.getItem('srm_theme') || 'dark';
  document.documentElement.setAttribute('data-theme', savedTheme);
  themeIcon.textContent = savedTheme === 'dark' ? '☀️' : '🌙';

  themeToggleBtn.addEventListener('click', () => {
    const current = document.documentElement.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('srm_theme', next);
    themeIcon.textContent = next === 'dark' ? '☀️' : '🌙';
  });

  // Settings
  const savedApiKey = localStorage.getItem('srm_gemini_api_key') || '';
  if (geminiApiKeyInput) geminiApiKeyInput.value = savedApiKey;

  saveSettingsBtn.addEventListener('click', () => {
    const key = geminiApiKeyInput.value.trim();
    localStorage.setItem('srm_gemini_api_key', key);
    closeAllModals();
    appendBotMessage("Settings updated! AI conversational mode is now configured.");
  });

  // Fetch initial knowledge data
  fetch('/api/data')
    .then(res => res.json())
    .then(data => {
      allCourses = data.courses || [];
      allExams = data.entrance_exams || [];
      populateCalculatorCourses(allCourses);
      populateCoursesCatalog(allCourses);
      renderExamTracker(allExams);
    })
    .catch(err => console.error("Error loading admissions data:", err));

  // Initial welcome message
  renderWelcomeMessage();

  // Send message on Enter (Shift+Enter for new line)
  chatTextarea.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  });

  sendBtn.addEventListener('click', handleSendMessage);

  // Clear chat
  clearChatBtn.addEventListener('click', () => {
    if (confirm("Reset conversation history?")) {
      messagesContainer.innerHTML = '';
      chatHistory = [];
      renderWelcomeMessage();
    }
  });

  // Action chips listener
  actionChipsContainer.addEventListener('click', (e) => {
    const chip = e.target.closest('.chip');
    if (chip) {
      const query = chip.getAttribute('data-query');
      if (query) {
        chatTextarea.value = query;
        handleSendMessage();
      }
    }
  });

  // Modal Handlers
  openFeeCalcBtn.addEventListener('click', () => openModal(feeCalculatorModal));
  openExamTrackerBtn.addEventListener('click', () => openModal(examTrackerModal));
  openCoursesCatalogBtn.addEventListener('click', () => openModal(coursesCatalogModal));
  openScholarshipBtn.addEventListener('click', () => {
    chatTextarea.value = "What scholarships are offered at SRM Kattankulathur?";
    handleSendMessage();
  });
  openSettingsBtn.addEventListener('click', () => openModal(settingsModal));

  document.querySelectorAll('.modal-close-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      const modalId = e.currentTarget.getAttribute('data-close');
      if (modalId) {
        document.getElementById(modalId).classList.remove('active');
      } else {
        closeAllModals();
      }
    });
  });

  document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) {
        closeAllModals();
      }
    });
  });

  function openModal(modal) {
    closeAllModals();
    modal.classList.add('active');
  }

  function closeAllModals() {
    document.querySelectorAll('.modal-overlay').forEach(m => m.classList.remove('active'));
  }

  // Calculator inputs listener
  [calcCourseSelect, calcHostelSelect, calcScholarshipSelect].forEach(elem => {
    elem.addEventListener('change', runFeeCalculation);
  });

  askCalculatedFeeBtn.addEventListener('click', () => {
    const courseId = calcCourseSelect.value;
    const course = allCourses.find(c => c.id === courseId);
    const courseName = course ? course.name : "this program";
    closeAllModals();
    chatTextarea.value = `Tell me the total fees with hostel and scholarship for ${courseName}`;
    handleSendMessage();
  });

  // Voice Search (Speech to text)
  if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-IN';

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      chatTextarea.value = transcript;
      voiceBtn.classList.remove('recording');
      handleSendMessage();
    };

    recognition.onerror = () => {
      voiceBtn.classList.remove('recording');
    };

    recognition.onend = () => {
      voiceBtn.classList.remove('recording');
    };

    voiceBtn.addEventListener('click', () => {
      if (voiceBtn.classList.contains('recording')) {
        recognition.stop();
        voiceBtn.classList.remove('recording');
      } else {
        recognition.start();
        voiceBtn.classList.add('recording');
      }
    });
  } else {
    voiceBtn.style.display = 'none';
  }

  // Auto-resize textarea
  chatTextarea.addEventListener('input', () => {
    chatTextarea.style.height = 'auto';
    chatTextarea.style.height = Math.min(chatTextarea.scrollHeight, 140) + 'px';
  });

  // Core Chat Handlers
  async function handleSendMessage() {
    const text = chatTextarea.value.trim();
    if (!text || isSending) return;

    isSending = true;
    chatTextarea.value = '';
    chatTextarea.style.height = 'auto';

    appendUserMessage(text);
    chatHistory.push({ role: 'user', content: text });

    const typingElement = showTypingIndicator();

    try {
      const apiKey = localStorage.getItem('srm_gemini_api_key') || '';
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: text,
          history: chatHistory.slice(-6),
          api_key: apiKey
        })
      });

      if (!response.ok) {
        throw new Error(`Server returned ${response.status}`);
      }

      const data = await response.json();
      removeTypingIndicator(typingElement);

      const botText = data.response || "No response received.";
      appendBotMessage(botText, data.cards);
      chatHistory.push({ role: 'model', content: botText });

      if (data.suggestions && data.suggestions.length > 0) {
        renderDynamicChips(data.suggestions);
      }
    } catch (err) {
      removeTypingIndicator(typingElement);
      appendBotMessage(`⚠️ Unable to connect to server: ${err.message}. Please verify the backend is running.`);
    } finally {
      isSending = false;
    }
  }

  function appendUserMessage(text) {
    const row = document.createElement('div');
    row.className = 'message-row user-row';
    row.innerHTML = `
      <div class="message-avatar">👤</div>
      <div class="message-bubble">${escapeHtml(text)}</div>
    `;
    messagesContainer.appendChild(row);
    scrollToBottom();
  }

  function appendBotMessage(markdownText, cards = []) {
    const row = document.createElement('div');
    row.className = 'message-row bot-row';

    // Parse markdown safely
    const parsedHtml = marked.parse(markdownText);

    let cardsHtml = '';
    if (cards && cards.length > 0) {
      cards.forEach(card => {
        if (card.type === 'course_fee_card') {
          const c = card.course;
          cardsHtml += `
            <div class="embedded-card">
              <div class="embedded-card-header">
                <span>💰 ${escapeHtml(c.name)} Fee Summary</span>
                <span class="embedded-badge">₹ INR</span>
              </div>
              <div><strong>Annual Tuition:</strong> ₹${formatIndianNumber(c.annual_tuition_fee)}</div>
              <div><strong>Approx 4-Yr Total:</strong> ₹${formatIndianNumber(c.approx_total_tuition)}</div>
              <div><strong>Hostel & Mess:</strong> Non-AC ~₹1,15,000/yr | AC ~₹2,15,000/yr</div>
              <button class="card-action-btn open-calc-prefill-btn" data-course-id="${c.id}">
                🧮 Open Fee Calculator for this branch
              </button>
            </div>
          `;
        } else if (card.type === 'exam_card') {
          const ex = card.data;
          cardsHtml += `
            <div class="embedded-card">
              <div class="embedded-card-header">
                <span>📝 ${escapeHtml(ex.name)} Details</span>
                <span class="embedded-badge">${escapeHtml(ex.mode || 'Online')}</span>
              </div>
              <div><strong>Eligibility:</strong> ${escapeHtml(ex.eligibility || '10+2 with 60% PCM')}</div>
              ${ex.marking_scheme ? `<div><strong>Marking:</strong> ${escapeHtml(ex.marking_scheme)}</div>` : ''}
              <button class="card-action-btn view-exam-guide-btn">
                📖 View Full Exam Guide
              </button>
            </div>
          `;
        }
      });
    }

    row.innerHTML = `
      <div class="message-avatar">🏛️</div>
      <div class="message-bubble">
        ${parsedHtml}
        ${cardsHtml}
      </div>
    `;
    messagesContainer.appendChild(row);

    // Attach listeners on newly rendered card buttons
    row.querySelectorAll('.open-calc-prefill-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const cId = e.currentTarget.getAttribute('data-course-id');
        if (cId) {
          calcCourseSelect.value = cId;
          runFeeCalculation();
          openModal(feeCalculatorModal);
        }
      });
    });

    row.querySelectorAll('.view-exam-guide-btn').forEach(btn => {
      btn.addEventListener('click', () => openModal(examTrackerModal));
    });

    scrollToBottom();
  }

  function showTypingIndicator() {
    const row = document.createElement('div');
    row.className = 'message-row bot-row typing-row';
    row.innerHTML = `
      <div class="message-avatar">🏛️</div>
      <div class="message-bubble typing-bubble">
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
      </div>
    `;
    messagesContainer.appendChild(row);
    scrollToBottom();
    return row;
  }

  function removeTypingIndicator(element) {
    if (element && element.parentNode) {
      element.parentNode.removeChild(element);
    }
  }

  function renderWelcomeMessage() {
    const welcomeText = `### 👋 Welcome to SRMIST Kattankulathur Admissions AI!

I am your dedicated academic advisor for **SRM Institute of Science and Technology (SRMIST)**, Kattankulathur (KTR) Main Campus, Chennai.

I can guide you on:
- 💰 **Exact Fee Structures (in ₹ INR)**: Annual tuition, AC/Non-AC hostels, mess choices, one-time caution deposits
- 🎓 **Undergraduate & Postgraduate Programs**: B.Tech CSE (Core & AI/ML/Data Science), ECE, Mechanical, MBA, MBBS, BCA
- 📝 **Entrance Exams**:
  - **SRMJEEE 2026/2027**: 125 MCQs, **ZERO negative marks**, Phase 1/2/3 schedules
  - **JEE Main Route**: Direct acceptance and top-rank scholarship criteria
- 🏆 **Scholarships**: 100% Founder's scholarship, Merit concessions (up to 75% fee waiver)
- 📊 **Cutoffs & Placements**: ₹1.02 Crore highest package, average packages, closing ranks

*Click any quick query pill below or type your question to begin!*`;

    appendBotMessage(welcomeText);
  }

  function renderDynamicChips(suggestions) {
    actionChipsContainer.innerHTML = '';
    suggestions.forEach(s => {
      const btn = document.createElement('button');
      btn.className = 'chip';
      btn.setAttribute('data-query', s);
      btn.textContent = s;
      actionChipsContainer.appendChild(btn);
    });
  }

  // Calculator logic
  function populateCalculatorCourses(courses) {
    calcCourseSelect.innerHTML = '';
    courses.forEach(c => {
      const opt = document.createElement('option');
      opt.value = c.id;
      opt.textContent = `${c.name} — ₹${formatIndianNumber(c.annual_tuition_fee)}/yr`;
      calcCourseSelect.appendChild(opt);
    });
    runFeeCalculation();
  }

  function runFeeCalculation() {
    const courseId = calcCourseSelect.value;
    const hostelIndex = parseInt(calcHostelSelect.value) || 0;
    const scholarshipPct = parseFloat(calcScholarshipSelect.value) || 0.0;

    const course = allCourses.find(c => c.id === courseId);
    if (!course) return;

    const tuition = course.annual_tuition_fee;
    const savings = tuition * (scholarshipPct / 100.0);
    const netTuition = tuition - savings;

    const hostelPrices = [115000, 145000, 215000, 260000, 315000];
    const hostelFee = hostelPrices[hostelIndex] || 215000;
    const oneTimeFee = 20000; // Registration + Caution Deposit

    const firstYearTotal = netTuition + hostelFee + oneTimeFee;
    const subsequentAnnual = netTuition + hostelFee;

    document.getElementById('calc-res-tuition').textContent = `₹${formatIndianNumber(tuition)}`;
    document.getElementById('calc-res-savings').textContent = `- ₹${formatIndianNumber(savings)} (${scholarshipPct}%)`;
    document.getElementById('calc-res-net-tuition').textContent = `₹${formatIndianNumber(netTuition)}`;
    document.getElementById('calc-res-hostel').textContent = `₹${formatIndianNumber(hostelFee)}`;
    document.getElementById('calc-res-first-year').textContent = `₹${formatIndianNumber(firstYearTotal)}`;
    document.getElementById('calc-res-subsequent').textContent = `₹${formatIndianNumber(subsequentAnnual)} / year`;
  }

  // Catalog table logic
  function populateCoursesCatalog(courses) {
    const tbody = document.getElementById('courses-table-body');
    const filterInput = document.getElementById('course-filter-input');

    function renderRows(items) {
      tbody.innerHTML = '';
      if (items.length === 0) {
        tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; padding: 20px;">No courses matching your search.</td></tr>`;
        return;
      }

      items.forEach(c => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
          <td><strong>${escapeHtml(c.name)}</strong><br><small style="color:var(--text-muted);">${escapeHtml(c.department || '')}</small></td>
          <td>${escapeHtml(c.degree)}</td>
          <td><strong style="color:var(--accent-gold);">₹${formatIndianNumber(c.annual_tuition_fee)}</strong></td>
          <td>${escapeHtml(c.expected_cutoff_rank || 'Merit Based')}</td>
          <td>${escapeHtml((c.entrance_exams || []).join(', '))}</td>
          <td>
            <button class="btn btn-secondary catalog-ask-btn" data-query="Tell me about ${escapeHtml(c.name)} fees and eligibility">
              Ask Bot
            </button>
          </td>
        `;
        tbody.appendChild(tr);
      });

      tbody.querySelectorAll('.catalog-ask-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
          const q = e.currentTarget.getAttribute('data-query');
          closeAllModals();
          chatTextarea.value = q;
          handleSendMessage();
        });
      });
    }

    renderRows(courses);

    filterInput.addEventListener('input', () => {
      const term = filterInput.value.toLowerCase().trim();
      const filtered = courses.filter(c => 
        c.name.toLowerCase().includes(term) ||
        (c.department && c.department.toLowerCase().includes(term)) ||
        c.degree.toLowerCase().includes(term)
      );
      renderRows(filtered);
    });
  }

  // Exam Tracker Modal rendering
  function renderExamTracker(exams) {
    const body = document.getElementById('exam-tracker-body');
    body.innerHTML = `
      <div style="display:flex; flex-direction:column; gap:16px;">
        <div style="background:rgba(245, 158, 11, 0.1); border:1px solid rgba(245, 158, 11, 0.3); padding:14px; border-radius:8px;">
          <h4 style="color:var(--accent-gold); margin-bottom:6px;">🌟 Critical Exam Insight for SRM Kattankulathur:</h4>
          <p style="font-size:0.88rem; color:var(--text-secondary);">
            <strong>SRMJEEE (UG)</strong> has <strong>ZERO NEGATIVE MARKING</strong>. You get +1 for each correct answer and 0 for incorrect responses. 
            Always attempt all 125 questions! Furthermore, <strong>JEE Main scores are accepted directly</strong>; candidates with 95+ percentile qualify for the 100% Founder's scholarship.
          </p>
        </div>

        <h4 style="color:var(--accent-blue-light);">SRMJEEE (UG) 125 Questions Exam Pattern</h4>
        <table class="data-table">
          <thead>
            <tr>
              <th>Section / Subject</th>
              <th>No. of Questions</th>
              <th>Marks</th>
            </tr>
          </thead>
          <tbody>
            <tr><td>Mathematics (or Biology)</td><td>40 Qs</td><td>40 Marks</td></tr>
            <tr><td>Physics</td><td>35 Qs</td><td>35 Marks</td></tr>
            <tr><td>Chemistry</td><td>35 Qs</td><td>35 Marks</td></tr>
            <tr><td>English</td><td>5 Qs</td><td>5 Marks</td></tr>
            <tr><td>Aptitude</td><td>10 Qs</td><td>10 Marks</td></tr>
            <tr><td><strong>Total</strong></td><td><strong>125 Questions</strong></td><td><strong>125 Marks (150 Mins)</strong></td></tr>
          </tbody>
        </table>

        <h4 style="color:var(--accent-gold); margin-top:10px;">SRMJEEE Phases Schedule</h4>
        <ul>
          <li><strong>Phase 1:</strong> Applications end mid-April | Exam late April</li>
          <li><strong>Phase 2:</strong> Applications end early June | Exam mid June</li>
          <li><strong>Phase 3:</strong> Applications end early July | Exam early July</li>
        </ul>
      </div>
    `;
  }

  // Helpers
  function formatIndianNumber(n) {
    const s = Math.round(n).toString();
    if (s.length <= 3) return s;
    const last3 = s.slice(-3);
    let rem = s.slice(0, -3);
    const chunks = [];
    while (rem.length > 0) {
      chunks.push(rem.slice(-2));
      rem = rem.slice(0, -2);
    }
    chunks.reverse();
    return chunks.join(',') + ',' + last3;
  }

  function escapeHtml(text) {
    if (!text) return '';
    return String(text)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }
});
