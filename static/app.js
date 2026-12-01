/**
 * EduTrack - Student Management System Client Application
 * Features user authentication, access restrictions, and CRUD management.
 */

(function () {
  'use strict';

  // State
  const state = {
    token: localStorage.getItem('edutrack_token') || null,
    currentUser: null,
    students: [],
    stats: null,
    searchQuery: '',
    selectedCourse: '',
    sortBy: 'id_asc',
    viewMode: 'table', // 'table' | 'grid'
    activeStudentForDelete: null,
    activeStudentForEdit: null,
  };

  // DOM Elements
  const elements = {
    // Auth & Views
    authContainer: document.getElementById('authContainer'),
    appLayout: document.getElementById('appLayout'),
    tabLoginBtn: document.getElementById('tabLoginBtn'),
    tabSignupBtn: document.getElementById('tabSignupBtn'),
    loginForm: document.getElementById('loginForm'),
    signupForm: document.getElementById('signupForm'),
    loginError: document.getElementById('loginError'),
    signupError: document.getElementById('signupError'),
    logoutBtn: document.getElementById('logoutBtn'),
    userNameDisplay: document.getElementById('userNameDisplay'),
    userRoleChip: document.getElementById('userRoleChip'),
    userAvatarMini: document.getElementById('userAvatarMini'),

    // Stats
    statTotalStudents: document.getElementById('statTotalStudents'),
    statAvgGrade: document.getElementById('statAvgGrade'),
    statTopStudent: document.getElementById('statTopStudent'),
    statCoursesCount: document.getElementById('statCoursesCount'),

    // Controls
    searchInput: document.getElementById('searchInput'),
    clearSearchBtn: document.getElementById('clearSearchBtn'),
    courseFilter: document.getElementById('courseFilter'),
    sortBySelect: document.getElementById('sortBySelect'),
    viewTableBtn: document.getElementById('viewTableBtn'),
    viewGridBtn: document.getElementById('viewGridBtn'),
    refreshBtn: document.getElementById('refreshBtn'),
    resultCountBadge: document.getElementById('resultCountBadge'),

    // Containers
    tableView: document.getElementById('tableView'),
    gridView: document.getElementById('gridView'),
    studentsTableBody: document.getElementById('studentsTableBody'),
    emptyState: document.getElementById('emptyState'),
    emptyStateMessage: document.getElementById('emptyStateMessage'),
    emptyStateAddBtn: document.getElementById('emptyStateAddBtn'),
    toastContainer: document.getElementById('toastContainer'),

    // Modals
    addModal: document.getElementById('addModal'),
    openAddModalBtn: document.getElementById('openAddModalBtn'),
    addStudentForm: document.getElementById('addStudentForm'),
    addFormError: document.getElementById('addFormError'),

    editModal: document.getElementById('editModal'),
    editStudentForm: document.getElementById('editStudentForm'),
    editStudentId: document.getElementById('editStudentId'),
    editStudentIdDisplay: document.getElementById('editStudentIdDisplay'),
    editName: document.getElementById('editName'),
    editAge: document.getElementById('editAge'),
    editEmail: document.getElementById('editEmail'),
    editCourse: document.getElementById('editCourse'),
    editGrade: document.getElementById('editGrade'),
    editFormError: document.getElementById('editFormError'),

    detailsModal: document.getElementById('detailsModal'),
    detailsAvatar: document.getElementById('detailsAvatar'),
    detailsName: document.getElementById('detailsName'),
    detailsIdTag: document.getElementById('detailsIdTag'),
    detailsCourseTag: document.getElementById('detailsCourseTag'),
    detailsAge: document.getElementById('detailsAge'),
    detailsStanding: document.getElementById('detailsStanding'),
    detailsEmail: document.getElementById('detailsEmail'),
    detailsGradeScore: document.getElementById('detailsGradeScore'),
    detailsGradeFill: document.getElementById('detailsGradeFill'),
    detailsEditBtn: document.getElementById('detailsEditBtn'),

    deleteModal: document.getElementById('deleteModal'),
    deleteStudentNameDisplay: document.getElementById('deleteStudentNameDisplay'),
    deleteStudentIdDisplay: document.getElementById('deleteStudentIdDisplay'),
    confirmDeleteBtn: document.getElementById('confirmDeleteBtn'),
  };

  // ----------------------------------------------------
  // Helpers
  // ----------------------------------------------------

  function getInitials(name) {
    if (!name) return 'ST';
    const parts = name.trim().split(/\s+/);
    if (parts.length === 1) return parts[0].substring(0, 2).toUpperCase();
    return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
  }

  function getGradeStanding(grade) {
    const num = parseFloat(grade);
    if (num >= 90) return { label: 'Excellent', class: 'badge-grade-excellent' };
    if (num >= 80) return { label: 'Good', class: 'badge-grade-good' };
    if (num >= 70) return { label: 'Satisfactory', class: 'badge-grade-average' };
    return { label: 'Needs Help', class: 'badge-grade-poor' };
  }

  function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;

    elements.toastContainer.appendChild(toast);

    setTimeout(() => {
      toast.style.animation = 'fadeOut 0.3s forwards';
      setTimeout(() => toast.remove(), 300);
    }, 3500);
  }

  function setupModalBackdropClose(modal) {
    modal.addEventListener('click', (e) => {
      const rect = modal.getBoundingClientRect();
      const isInDialog = (
        rect.top <= e.clientY &&
        e.clientY <= rect.top + rect.height &&
        rect.left <= e.clientX &&
        e.clientX <= rect.left + rect.width
      );
      if (!isInDialog) {
        modal.close();
      }
    });
  }

  function escapeHTML(str) {
    if (!str) return '';
    return str
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  // ----------------------------------------------------
  // Authenticated API Fetch Wrapper
  // ----------------------------------------------------

  async function authFetch(url, options = {}) {
    const headers = options.headers || {};
    if (state.token) {
      headers['Authorization'] = `Bearer ${state.token}`;
    }

    const res = await fetch(url, { ...options, headers });

    if (res.status === 401) {
      // Session expired or unauthenticated
      handleLogout();
      showToast('Session expired. Please sign in.', 'warning');
      throw new Error('Unauthorized');
    }

    return res;
  }

  // ----------------------------------------------------
  // Authentication Flows
  // ----------------------------------------------------

  async function checkAuthAndInit() {
    if (!state.token) {
      showAuthScreen();
      return;
    }

    try {
      const res = await fetch('/api/auth/me', {
        headers: { 'Authorization': `Bearer ${state.token}` }
      });

      if (!res.ok) {
        throw new Error('Invalid token');
      }

      state.currentUser = await res.json();
      showAppScreen();
      await loadData();
    } catch {
      handleLogout();
    }
  }

  function showAuthScreen() {
    elements.authContainer.style.display = 'flex';
    elements.appLayout.style.display = 'none';
  }

  function showAppScreen() {
    elements.authContainer.style.display = 'none';
    elements.appLayout.style.display = 'flex';

    if (state.currentUser) {
      elements.userNameDisplay.textContent = state.currentUser.username;
      elements.userRoleChip.textContent = state.currentUser.role;
      elements.userAvatarMini.textContent = state.currentUser.username.substring(0, 1).toUpperCase();
    }
  }

  async function handleLoginSubmit(e) {
    e.preventDefault();
    elements.loginError.style.display = 'none';

    const username = document.getElementById('loginUsername').value.trim();
    const password = document.getElementById('loginPassword').value;

    try {
      const res = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Sign in failed');
      }

      state.token = data.token;
      state.currentUser = data.user;
      localStorage.setItem('edutrack_token', data.token);

      elements.loginForm.reset();
      showAppScreen();
      showToast(`Welcome back, ${state.currentUser.username}!`, 'success');
      await loadData();
    } catch (err) {
      elements.loginError.textContent = err.message;
      elements.loginError.style.display = 'block';
    }
  }

  async function handleSignupSubmit(e) {
    e.preventDefault();
    elements.signupError.style.display = 'none';

    const username = document.getElementById('signupUsername').value.trim();
    const email = document.getElementById('signupEmail').value.trim();
    const role = document.getElementById('signupRole').value;
    const password = document.getElementById('signupPassword').value;
    const confirmPassword = document.getElementById('signupConfirmPassword').value;

    if (password !== confirmPassword) {
      elements.signupError.textContent = 'Passwords do not match.';
      elements.signupError.style.display = 'block';
      return;
    }

    try {
      const res = await fetch('/api/auth/signup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, email, password, role })
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Sign up failed');
      }

      state.token = data.token;
      state.currentUser = data.user;
      localStorage.setItem('edutrack_token', data.token);

      elements.signupForm.reset();
      showAppScreen();
      showToast(`Account created! Welcome, ${state.currentUser.username}!`, 'success');
      await loadData();
    } catch (err) {
      elements.signupError.textContent = err.message;
      elements.signupError.style.display = 'block';
    }
  }

  async function handleLogout() {
    if (state.token) {
      try {
        await fetch('/api/auth/logout', {
          method: 'POST',
          headers: { 'Authorization': `Bearer ${state.token}` }
        });
      } catch {
        // ignore network error on logout
      }
    }

    state.token = null;
    state.currentUser = null;
    localStorage.removeItem('edutrack_token');
    showAuthScreen();
  }

  // ----------------------------------------------------
  // Data Loading
  // ----------------------------------------------------

  async function loadData() {
    try {
      const [studentsRes, statsRes] = await Promise.all([
        authFetch('/api/students'),
        authFetch('/api/stats')
      ]);

      state.students = await studentsRes.json();
      state.stats = await statsRes.json();

      updateStatsUI();
      populateCourseFilter();
      renderDirectory();
    } catch (err) {
      if (err.message !== 'Unauthorized') {
        console.error(err);
        showToast('Error loading data from server', 'error');
      }
    }
  }

  function updateStatsUI() {
    if (!state.stats) return;

    elements.statTotalStudents.textContent = state.stats.total;
    elements.statAvgGrade.textContent = state.stats.total > 0
      ? `${state.stats.average_grade.toFixed(1)}%`
      : '—';

    if (state.stats.top_student) {
      elements.statTopStudent.textContent = `${state.stats.top_student.name} (${state.stats.top_student.grade.toFixed(1)}%)`;
      elements.statTopStudent.title = `${state.stats.top_student.name} - Grade: ${state.stats.top_student.grade}%`;
    } else {
      elements.statTopStudent.textContent = '—';
    }

    elements.statCoursesCount.textContent = state.stats.courses_count;
  }

  function populateCourseFilter() {
    const currentSelected = elements.courseFilter.value;
    const courses = Array.from(new Set(state.students.map(s => s.course))).sort();

    elements.courseFilter.innerHTML = '<option value="">All Courses</option>';
    courses.forEach(course => {
      const opt = document.createElement('option');
      opt.value = course;
      opt.textContent = course;
      if (course === currentSelected) {
        opt.selected = true;
      }
      elements.courseFilter.appendChild(opt);
    });
  }

  function getFilteredAndSortedStudents() {
    let result = [...state.students];

    // Filter by query
    if (state.searchQuery) {
      const q = state.searchQuery.toLowerCase();
      result = result.filter(s =>
        s.student_id.toLowerCase().includes(q) ||
        s.name.toLowerCase().includes(q) ||
        s.email.toLowerCase().includes(q) ||
        s.course.toLowerCase().includes(q)
      );
    }

    // Filter by course
    if (state.selectedCourse) {
      result = result.filter(s => s.course.toLowerCase() === state.selectedCourse.toLowerCase());
    }

    // Sort
    const [field, order] = state.sortBy.split('_');
    const isAsc = order === 'asc';

    result.sort((a, b) => {
      if (field === 'id') {
        return isAsc ? a.student_id.localeCompare(b.student_id) : b.student_id.localeCompare(a.student_id);
      }
      if (field === 'name') {
        return isAsc ? a.name.localeCompare(b.name) : b.name.localeCompare(a.name);
      }
      if (field === 'grade') {
        return isAsc ? a.grade - b.grade : b.grade - a.grade;
      }
      if (field === 'age') {
        return isAsc ? a.age - b.age : b.age - a.age;
      }
      return 0;
    });

    return result;
  }

  function renderDirectory() {
    const filtered = getFilteredAndSortedStudents();
    elements.resultCountBadge.textContent = filtered.length;

    if (filtered.length === 0) {
      elements.tableView.style.display = 'none';
      elements.gridView.style.display = 'none';
      elements.emptyState.style.display = 'flex';
      elements.emptyStateMessage.textContent = state.searchQuery || state.selectedCourse
        ? 'No students match your active filters.'
        : 'No student records in the system yet. Click "Add Student" to create your first record.';
      return;
    }

    elements.emptyState.style.display = 'none';

    if (state.viewMode === 'table') {
      elements.tableView.style.display = 'block';
      elements.gridView.style.display = 'none';
      renderTableView(filtered);
    } else {
      elements.tableView.style.display = 'none';
      elements.gridView.style.display = 'grid';
      renderGridView(filtered);
    }
  }

  function renderTableView(students) {
    elements.studentsTableBody.innerHTML = '';

    students.forEach(student => {
      const standing = getGradeStanding(student.grade);
      const initials = getInitials(student.name);

      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td><span class="id-badge">${escapeHTML(student.student_id)}</span></td>
        <td>
          <div class="student-cell-name">
            <div class="student-avatar">${initials}</div>
            <strong>${escapeHTML(student.name)}</strong>
          </div>
        </td>
        <td>${student.age} yrs</td>
        <td><span style="color: var(--text-muted);">${escapeHTML(student.email)}</span></td>
        <td><span class="badge badge-neutral">${escapeHTML(student.course)}</span></td>
        <td>
          <span class="badge ${standing.class}">
            ${student.grade.toFixed(2)}%
          </span>
        </td>
        <td style="text-align: right;">
          <div class="action-buttons">
            <button class="btn-icon" data-action="details" data-id="${student.student_id}" title="View Profile">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                <circle cx="12" cy="12" r="3"></circle>
              </svg>
            </button>
            <button class="btn-icon" data-action="edit" data-id="${student.student_id}" title="Edit Student">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
                <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
              </svg>
            </button>
            <button class="btn-icon btn-icon-danger" data-action="delete" data-id="${student.student_id}" title="Delete Record">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <polyline points="3 6 5 6 21 6"></polyline>
                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
              </svg>
            </button>
          </div>
        </td>
      `;
      elements.studentsTableBody.appendChild(tr);
    });
  }

  function renderGridView(students) {
    elements.gridView.innerHTML = '';

    students.forEach(student => {
      const standing = getGradeStanding(student.grade);
      const initials = getInitials(student.name);

      const card = document.createElement('div');
      card.className = 'student-card';
      card.innerHTML = `
        <div class="student-card-header">
          <div class="student-card-title-group">
            <div class="student-avatar">${initials}</div>
            <div>
              <h4 class="student-card-name">${escapeHTML(student.name)}</h4>
              <p class="student-card-meta"><span class="id-badge">${escapeHTML(student.student_id)}</span> &bull; ${student.age} yrs</p>
            </div>
          </div>
          <span class="badge ${standing.class}">${student.grade.toFixed(2)}%</span>
        </div>

        <div class="student-card-body">
          <div class="card-info-row">
            <span>Program</span>
            <span class="card-info-value">${escapeHTML(student.course)}</span>
          </div>
          <div class="card-info-row">
            <span>Email</span>
            <span class="card-info-value" style="font-size: 0.8rem; overflow: hidden; text-overflow: ellipsis; max-width: 170px;">${escapeHTML(student.email)}</span>
          </div>
        </div>

        <div class="student-card-footer">
          <button class="btn btn-outline btn-sm" data-action="details" data-id="${student.student_id}">
            View Details
          </button>
          <div class="action-buttons">
            <button class="btn-icon" data-action="edit" data-id="${student.student_id}" title="Edit Student">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
                <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
              </svg>
            </button>
            <button class="btn-icon btn-icon-danger" data-action="delete" data-id="${student.student_id}" title="Delete Record">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <polyline points="3 6 5 6 21 6"></polyline>
                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
              </svg>
            </button>
          </div>
        </div>
      `;
      elements.gridView.appendChild(card);
    });
  }

  // ----------------------------------------------------
  // Action Handlers
  // ----------------------------------------------------

  function openDetailsModal(studentId) {
    const student = state.students.find(s => s.student_id.toLowerCase() === studentId.toLowerCase());
    if (!student) return;

    const standing = getGradeStanding(student.grade);
    elements.detailsAvatar.textContent = getInitials(student.name);
    elements.detailsName.textContent = student.name;
    elements.detailsIdTag.textContent = student.student_id;
    elements.detailsCourseTag.textContent = student.course;
    elements.detailsAge.textContent = `${student.age} years old`;
    elements.detailsStanding.textContent = standing.label;
    elements.detailsStanding.className = `badge ${standing.class}`;
    elements.detailsEmail.textContent = student.email;
    elements.detailsEmail.href = `mailto:${student.email}`;
    elements.detailsGradeScore.textContent = `${student.grade.toFixed(2)}%`;
    elements.detailsGradeFill.style.width = `${Math.min(100, Math.max(0, student.grade))}%`;

    elements.detailsEditBtn.onclick = () => {
      elements.detailsModal.close();
      openEditModal(student.student_id);
    };

    elements.detailsModal.showModal();
  }

  function openEditModal(studentId) {
    const student = state.students.find(s => s.student_id.toLowerCase() === studentId.toLowerCase());
    if (!student) return;

    state.activeStudentForEdit = student;
    elements.editStudentId.value = student.student_id;
    elements.editStudentIdDisplay.textContent = `${student.name} (${student.student_id})`;
    elements.editName.value = student.name;
    elements.editAge.value = student.age;
    elements.editEmail.value = student.email;
    elements.editCourse.value = student.course;
    elements.editGrade.value = student.grade;
    elements.editFormError.style.display = 'none';

    elements.editModal.showModal();
  }

  function openDeleteModal(studentId) {
    const student = state.students.find(s => s.student_id.toLowerCase() === studentId.toLowerCase());
    if (!student) return;

    state.activeStudentForDelete = student;
    elements.deleteStudentNameDisplay.textContent = student.name;
    elements.deleteStudentIdDisplay.textContent = `ID: ${student.student_id}`;

    elements.deleteModal.showModal();
  }

  // ----------------------------------------------------
  // Form Submissions
  // ----------------------------------------------------

  async function handleAddStudent(e) {
    e.preventDefault();
    elements.addFormError.style.display = 'none';

    const payload = {
      student_id: document.getElementById('addStudentId').value.trim(),
      name: document.getElementById('addName').value.trim(),
      age: parseInt(document.getElementById('addAge').value, 10),
      email: document.getElementById('addEmail').value.trim(),
      course: document.getElementById('addCourse').value.trim(),
      grade: parseFloat(document.getElementById('addGrade').value),
    };

    try {
      const res = await authFetch('/api/students', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Failed to create student.');
      }

      elements.addStudentForm.reset();
      elements.addModal.close();
      showToast(`Student '${payload.name}' added successfully!`, 'success');
      await loadData();
    } catch (err) {
      if (err.message !== 'Unauthorized') {
        elements.addFormError.textContent = err.message;
        elements.addFormError.style.display = 'block';
      }
    }
  }

  async function handleEditStudent(e) {
    e.preventDefault();
    elements.editFormError.style.display = 'none';

    const studentId = elements.editStudentId.value;
    const payload = {
      name: elements.editName.value.trim(),
      age: parseInt(elements.editAge.value, 10),
      email: elements.editEmail.value.trim(),
      course: elements.editCourse.value.trim(),
      grade: parseFloat(elements.editGrade.value),
    };

    try {
      const res = await authFetch(`/api/students/${encodeURIComponent(studentId)}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Failed to update student.');
      }

      elements.editModal.close();
      showToast(`Student '${studentId}' updated successfully!`, 'success');
      await loadData();
    } catch (err) {
      if (err.message !== 'Unauthorized') {
        elements.editFormError.textContent = err.message;
        elements.editFormError.style.display = 'block';
      }
    }
  }

  async function handleConfirmDelete() {
    if (!state.activeStudentForDelete) return;
    const student = state.activeStudentForDelete;

    try {
      const res = await authFetch(`/api/students/${encodeURIComponent(student.student_id)}`, {
        method: 'DELETE'
      });

      if (!res.ok) {
        const data = await res.json();
        throw new Error(data.detail || 'Failed to delete student.');
      }

      elements.deleteModal.close();
      showToast(`Student '${student.name}' removed.`, 'warning');
      state.activeStudentForDelete = null;
      await loadData();
    } catch (err) {
      if (err.message !== 'Unauthorized') {
        showToast(err.message, 'error');
      }
    }
  }

  // ----------------------------------------------------
  // Event Listeners Setup
  // ----------------------------------------------------

  function setupEventListeners() {
    // Auth Tab Switchers
    elements.tabLoginBtn.addEventListener('click', () => {
      elements.tabLoginBtn.classList.add('active');
      elements.tabSignupBtn.classList.remove('active');
      elements.loginForm.style.display = 'flex';
      elements.signupForm.style.display = 'none';
      elements.loginError.style.display = 'none';
    });

    elements.tabSignupBtn.addEventListener('click', () => {
      elements.tabSignupBtn.classList.add('active');
      elements.tabLoginBtn.classList.remove('active');
      elements.signupForm.style.display = 'flex';
      elements.loginForm.style.display = 'none';
      elements.signupError.style.display = 'none';
    });

    // Auth Forms
    elements.loginForm.addEventListener('submit', handleLoginSubmit);
    elements.signupForm.addEventListener('submit', handleSignupSubmit);
    elements.logoutBtn.addEventListener('click', handleLogout);

    // Open Add Modal
    elements.openAddModalBtn.addEventListener('click', () => {
      elements.addStudentForm.reset();
      elements.addFormError.style.display = 'none';
      elements.addModal.showModal();
    });

    elements.emptyStateAddBtn.addEventListener('click', () => {
      elements.addStudentForm.reset();
      elements.addFormError.style.display = 'none';
      elements.addModal.showModal();
    });

    // Close Modals buttons
    document.querySelectorAll('[data-close-modal]').forEach(btn => {
      btn.addEventListener('click', () => {
        const modalId = btn.getAttribute('data-close-modal');
        const modal = document.getElementById(modalId);
        if (modal) modal.close();
      });
    });

    // Backdrop click close for dialogs
    [elements.addModal, elements.editModal, elements.detailsModal, elements.deleteModal].forEach(setupModalBackdropClose);

    // Form Submissions
    elements.addStudentForm.addEventListener('submit', handleAddStudent);
    elements.editStudentForm.addEventListener('submit', handleEditStudent);
    elements.confirmDeleteBtn.addEventListener('click', handleConfirmDelete);

    // Search input
    elements.searchInput.addEventListener('input', (e) => {
      state.searchQuery = e.target.value.trim();
      elements.clearSearchBtn.style.display = state.searchQuery ? 'block' : 'none';
      renderDirectory();
    });

    elements.clearSearchBtn.addEventListener('click', () => {
      elements.searchInput.value = '';
      state.searchQuery = '';
      elements.clearSearchBtn.style.display = 'none';
      elements.searchInput.focus();
      renderDirectory();
    });

    // Course filter
    elements.courseFilter.addEventListener('change', (e) => {
      state.selectedCourse = e.target.value;
      renderDirectory();
    });

    // Sort Selector
    elements.sortBySelect.addEventListener('change', (e) => {
      state.sortBy = e.target.value;
      renderDirectory();
    });

    // View toggles
    elements.viewTableBtn.addEventListener('click', () => {
      state.viewMode = 'table';
      elements.viewTableBtn.classList.add('active');
      elements.viewGridBtn.classList.remove('active');
      renderDirectory();
    });

    elements.viewGridBtn.addEventListener('click', () => {
      state.viewMode = 'grid';
      elements.viewGridBtn.classList.add('active');
      elements.viewTableBtn.classList.remove('active');
      renderDirectory();
    });

    // Refresh button
    elements.refreshBtn.addEventListener('click', async () => {
      elements.refreshBtn.classList.add('btn-loading');
      await loadData();
      showToast('Data refreshed from storage.', 'success');
      elements.refreshBtn.classList.remove('btn-loading');
    });

    // Action button clicks inside Table & Grid views (delegated)
    const handleDirectoryAction = (e) => {
      const btn = e.target.closest('[data-action]');
      if (!btn) return;
      const action = btn.getAttribute('data-action');
      const studentId = btn.getAttribute('data-id');

      if (action === 'details') {
        openDetailsModal(studentId);
      } else if (action === 'edit') {
        openEditModal(studentId);
      } else if (action === 'delete') {
        openDeleteModal(studentId);
      }
    };

    elements.tableView.addEventListener('click', handleDirectoryAction);
    elements.gridView.addEventListener('click', handleDirectoryAction);
  }

  // ----------------------------------------------------
  // Init
  // ----------------------------------------------------
  document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    checkAuthAndInit();
  });

})();
