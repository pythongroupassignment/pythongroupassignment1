import { useState } from 'react'
import './App.css'

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000/api'

const groupMembers = [
  { name: 'Samrawit Birhanu', id: 'TTBR/0204/18' },
  { name: 'Temesgen Asamnew', id: 'TTBR/0236/18' },
  { name: 'Abdi Abebe', id: 'TTBR/0002/18' },
  { name: 'Huzeyfa Mifta', id: 'TTBR/0131/18' },
]

const emptyStudent = {
  student_id: '',
  full_name: '',
  email: '',
  program: '',
  password: '',
  cgpa: '0.00',
}

function App() {
  const [role, setRole] = useState('student')
  const [token, setToken] = useState('')
  const [loggedIn, setLoggedIn] = useState(false)

  const [key, setKey] = useState('')
  const [registrationKey, setRegistrationKey] = useState('')
  const [studentId, setStudentId] = useState('')
  const [password, setPassword] = useState('')

  const [form, setForm] = useState(emptyStudent)
  const [editingId, setEditingId] = useState(null)
  const [searchId, setSearchId] = useState('')
  const [foundStudent, setFoundStudent] = useState(null)
  const [cgpa, setCgpa] = useState('')

  const [students, setStudents] = useState([])
  const [myStudent, setMyStudent] = useState(null)
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  // Common API request function
  async function request(path, method = 'GET', data, authenticated = true) {
    try {
      const headers = {
        'Content-Type': 'application/json',
      }

      if (authenticated && token) {
        headers.Authorization = `Bearer ${token}`
      }

      const response = await fetch(API + path, {
        method,
        headers,
        body: data === undefined ? undefined : JSON.stringify(data),
      })

      const result = await response.json()

      if (!response.ok) {
        throw new Error(result.message || 'Request failed.')
      }

      return result
    } catch (error) {
      setMessage(error.message)
      return null
    }
  }

  // Select user role
  function changeRole(nextRole) {
    setRole(nextRole)
    setToken('')
    setLoggedIn(false)
    setKey('')
    setRegistrationKey('')
    setStudentId('')
    setPassword('')
    setForm(emptyStudent)
    setStudents([])
    setMyStudent(null)
    setEditingId(null)
    setSearchId('')
    setFoundStudent(null)
    setCgpa('')
    setMessage('')
  }

  // Login
  async function login(event) {
    event.preventDefault()
    setBusy(true)
    setMessage('')

    const data = role === 'student'
      ? {
          role: 'student',
          student_id: studentId,
          password,
        }
      : {
          role,
          key,
        }

    const result = await request('/auth/login', 'POST', data, false)

    if (result) {
      setToken(result.token)
      setLoggedIn(true)
      setMessage(`Welcome! You are logged in as ${role}.`)
    }

    setBusy(false)
  }

  // Student self-registration
  async function registerStudent(event) {
    event.preventDefault()
    setBusy(true)
    setMessage('')

    const data = {
      ...form,
      cgpa: Number(form.cgpa),
      registration_key: registrationKey,
    }

    const result = await request('/students/register', 'POST', data, false)

    if (result) {
      setForm(emptyStudent)
      setRegistrationKey('')
      setMessage('Registration successful. You can now log in.')
    }

    setBusy(false)
  }

  // Registrar: create a student
  async function createStudent(event) {
    event.preventDefault()
    setBusy(true)
    setMessage('')

    const data = {
      ...form,
      cgpa: Number(form.cgpa),
    }

    const result = await request('/registrar/students', 'POST', data)

    if (result) {
      setForm(emptyStudent)
      setMessage('Student registered successfully.')
      await loadStudents()
    }

    setBusy(false)
  }

  // Registrar: load all students
  async function loadStudents() {
    const result = await request('/registrar/students')

    if (result) {
      setStudents(result.students || [])
    }
  }

  // Find a student by ID
  async function findStudent(event) {
    event.preventDefault()

    const id = searchId.trim()

    if (!id) {
      setMessage('Enter a student ID.')
      return
    }

    setBusy(true)
    setMessage('')
    setStudents([])
    setFoundStudent(null)
    setEditingId(null)
    setForm(emptyStudent)
    setCgpa('')

    if (role === 'registrar') {
      const result = await request('/registrar/students')

      if (result) {
        const student = (result.students || []).find(
          item =>
            String(item.student_id).trim().toLowerCase() ===
            id.toLowerCase()
        )

        if (student) {
          setFoundStudent(student)
          setMessage('Student found.')
        } else {
          setMessage('Student not found.')
        }
      }
    } else if (role === 'teacher') {
      const result = await request(
        `/teacher/students/${encodeURIComponent(id)}`
      )

      if (result) {
        if (result.student) {
          setFoundStudent(result.student)
          setMessage('Student found.')
        } else {
          setMessage('Student not found.')
        }
      }
    }

    setBusy(false)
  }

  // Registrar: start editing a student
  function startEdit(student) {
    setEditingId(student.student_id)

    setForm({
      student_id: student.student_id,
      full_name: student.full_name || student.name || '',
      email: student.email || '',
      program: student.program || '',
      password: '',
      cgpa: String(student.cgpa ?? 0),
    })

    setMessage('Edit the student details, then save changes.')
  }

  // Registrar: save edited student details
  async function updateStudent(event) {
    event.preventDefault()
    setBusy(true)
    setMessage('')

    const data = {
      full_name: form.full_name,
      email: form.email,
      program: form.program,
    }

    const result = await request(
      `/registrar/students/${encodeURIComponent(editingId)}`,
      'PUT',
      data
    )

    if (result) {
      setEditingId(null)
      setForm(emptyStudent)
      setFoundStudent(null)
      setSearchId('')
      setMessage('Student information updated.')
      await loadStudents()
    }

    setBusy(false)
  }

  // Registrar: delete a student
  async function deleteStudent(id) {
    if (!window.confirm('Are you sure you want to delete this student?')) {
      return
    }

    setBusy(true)
    setMessage('')

    const result = await request(
      `/registrar/students/${encodeURIComponent(id)}`,
      'DELETE'
    )

    if (result) {
      if (editingId === id) {
        setEditingId(null)
        setForm(emptyStudent)
      }

      setFoundStudent(null)
      setSearchId('')
      setMessage('Student deleted successfully.')
      await loadStudents()
    }

    setBusy(false)
  }

  // Teacher: update only the found student's CGPA
  async function updateCgpa(event) {
    event.preventDefault()

    if (!foundStudent) {
      setMessage('Find a student first.')
      return
    }

    const value = Number(cgpa)

    if (
      cgpa.trim() === '' ||
      !Number.isFinite(value) ||
      value < 0 ||
      value > 4
    ) {
      setMessage('CGPA must be between 0.00 and 4.00.')
      return
    }

    setBusy(true)
    setMessage('')

    const id = foundStudent.student_id

    const result = await request(
      `/teacher/students/${encodeURIComponent(id)}/cgpa`,
      'PATCH',
      { cgpa: value }
    )

    if (result) {
      setFoundStudent(current => ({
        ...current,
        cgpa: value,
      }))

      setCgpa('')
      setMessage(`CGPA updated successfully for ${id}.`)
    }

    setBusy(false)
  }

  // Student: view personal information
  async function loadMyInformation() {
    const result = await request('/student/me')

    if (result) {
      setMyStudent(result.student)
    }
  }

  // Teacher: export student records
  async function exportStudents() {
    const result = await request('/teacher/export', 'POST')

    if (result) {
      setMessage(`Export successful! File saved at: ${result.file}`)
    }
  }

  // Logout
  async function logout() {
    await request('/auth/logout', 'POST')

    setToken('')
    setLoggedIn(false)
    setStudents([])
    setMyStudent(null)
    setKey('')
    setRegistrationKey('')
    setPassword('')
    setStudentId('')
    setForm(emptyStudent)
    setEditingId(null)
    setSearchId('')
    setFoundStudent(null)
    setCgpa('')
    setMessage('You have logged out.')
  }

  // Student form fields
  function studentFields(includeCgpa = true) {
    return (
      <>
        <label>
          Student ID
          <input
            value={form.student_id}
            onChange={e =>
              setForm({ ...form, student_id: e.target.value })
            }
            disabled={editingId !== null}
            required
          />
        </label>

        <label>
          Full name
          <input
            value={form.full_name}
            onChange={e =>
              setForm({ ...form, full_name: e.target.value })
            }
            required
          />
        </label>

        <label>
          Email
          <input
            type="email"
            value={form.email}
            onChange={e =>
              setForm({ ...form, email: e.target.value })
            }
            required
          />
        </label>

        <label>
          Program
          <input
            value={form.program}
            onChange={e =>
              setForm({ ...form, program: e.target.value })
            }
            required
          />
        </label>

        {editingId === null && (
          <label>
            Student password
            <input
              type="password"
              minLength="8"
              value={form.password}
              onChange={e =>
                setForm({ ...form, password: e.target.value })
              }
              required
            />
          </label>
        )}

        {includeCgpa && (
          <label>
            Initial CGPA
            <input
              type="number"
              min="0"
              max="4"
              step="0.01"
              value={form.cgpa}
              onChange={e =>
                setForm({ ...form, cgpa: e.target.value })
              }
              required
            />
          </label>
        )}
      </>
    )
  }

  // Search form shared by registrar and teacher
  function searchForm() {
    return (
      <form onSubmit={findStudent}>
        <label>
          Student ID
          <input
            value={searchId}
            onChange={e => {
              setSearchId(e.target.value)
              setFoundStudent(null)
              setStudents([])
              setEditingId(null)
              setForm(emptyStudent)
              setCgpa('')
              setMessage('')
            }}
            placeholder="Enter student ID"
            required
          />
        </label>

        <button disabled={busy}>
          {busy ? 'Please wait...' : 'Find Student'}
        </button>
      </form>
    )
  }

  return (
    <main className="app">
      <h1>
        <img
          src="/logo.png"
          alt="Group logo"
          style={{
            width: '50px',
            height: '50px',
            objectFit: 'contain',
            verticalAlign: 'middle',
            marginRight: '12px',
          }}
        />
        Student Registration System
      </h1>

      {!loggedIn && (
        <div className="auth-layout">
          <section className="auth-main">
            <h2>Select Your Role</h2>

            <div className="role-buttons">
              <button onClick={() => changeRole('student')} disabled={busy}>
                Student
              </button>

              <button onClick={() => changeRole('registrar')} disabled={busy}>
                Registrar
              </button>

              <button onClick={() => changeRole('teacher')} disabled={busy}>
                Teacher
              </button>
            </div>

            <h2>
              {role.charAt(0).toUpperCase() + role.slice(1)} Login
            </h2>

            <form onSubmit={login}>
              {role === 'student' ? (
                <>
                  <label>
                    Student ID
                    <input
                      value={studentId}
                      onChange={e => setStudentId(e.target.value)}
                      required
                    />
                  </label>

                  <label>
                    Password
                    <input
                      type="password"
                      value={password}
                      onChange={e => setPassword(e.target.value)}
                      required
                    />
                  </label>
                </>
              ) : (
                <label>
                  {role.charAt(0).toUpperCase() + role.slice(1)} Key
                  <input
                    type="password"
                    value={key}
                    onChange={e => setKey(e.target.value)}
                    required
                  />
                </label>
              )}

              <button disabled={busy}>
                {busy ? 'Please wait...' : 'Login'}
              </button>
            </form>

            {role === 'student' && (
              <>
                <hr />
                <h2>New Student Registration</h2>

                <form onSubmit={registerStudent}>
                  {studentFields()}

                  <label>
                    Student Registration Key
                    <input
                      type="password"
                      value={registrationKey}
                      onChange={e => setRegistrationKey(e.target.value)}
                      required
                    />
                  </label>

                  <button disabled={busy}>
                    Register as Student
                  </button>
                </form>
              </>
            )}

            {message && (
              <p className="message" role="status">{message}</p>
            )}
          </section>

          <aside className="group-members">
            <h2>Our Group Members</h2>
            <p className="group-subtitle">
              Student Registration System Project
            </p>

            {groupMembers.map((member, index) => (
              <div className="member-card" key={member.id}>
                <div className="member-number">{index + 1}</div>
                <div>
                  <h3>{member.name}</h3>
                  <p>{member.id}</p>
                </div>
              </div>
            ))}
          </aside>
        </div>
      )}

      {loggedIn && (
        <>
          <div className="dashboard-header">
            <h2>
              {role.charAt(0).toUpperCase() + role.slice(1)} Dashboard
            </h2>
            <button onClick={logout} disabled={busy}>
              Logout
            </button>
          </div>

          {/* STUDENT DASHBOARD */}
          {role === 'student' && (
            <section>
              <h3>My Academic Information</h3>

              <button onClick={loadMyInformation} disabled={busy}>
                View My Information
              </button>

              {message && (
                <p className="message" role="status">{message}</p>
              )}

              {myStudent && (
                <div className="student-card">
                  <p><strong>Student ID:</strong> {myStudent.student_id}</p>
                  <p>
                    <strong>Name:</strong>{' '}
                    {myStudent.full_name || myStudent.name}
                  </p>
                  <p><strong>Email:</strong> {myStudent.email}</p>
                  <p><strong>Program:</strong> {myStudent.program}</p>
                  <p>
                    <strong>CGPA:</strong>{' '}
                    {Number(myStudent.cgpa).toFixed(2)}
                  </p>
                </div>
              )}
            </section>
          )}

          {/* REGISTRAR DASHBOARD */}
          {role === 'registrar' && (
            <section>
              <h3>Find by ID</h3>
              {searchForm()}

              {message && (
                <p className="message" role="status">{message}</p>
              )}

              {/* Search result directly below Find by ID */}
              {foundStudent && (
                <div className="student-card">
                  <p><strong>ID:</strong> {foundStudent.student_id}</p>
                  <p>
                    <strong>Name:</strong>{' '}
                    {foundStudent.full_name || foundStudent.name}
                  </p>
                  <p><strong>Email:</strong> {foundStudent.email}</p>
                  <p><strong>Program:</strong> {foundStudent.program}</p>
                  <p>
                    <strong>CGPA:</strong>{' '}
                    {Number(foundStudent.cgpa).toFixed(2)}
                  </p>

                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => startEdit(foundStudent)}
                  >
                    Edit Student
                  </button>

                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => deleteStudent(foundStudent.student_id)}
                  >
                    Delete Student
                  </button>
                </div>
              )}

              <hr />

              <h3>{editingId ? 'Edit Student' : 'Register New Student'}</h3>

              <form onSubmit={editingId ? updateStudent : createStudent}>
                {studentFields(false)}

                <button disabled={busy}>
                  {editingId ? 'Save Changes' : 'Register Student'}
                </button>

                {editingId && (
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => {
                      setEditingId(null)
                      setForm(emptyStudent)
                      setMessage('')
                    }}
                  >
                    Cancel Editing
                  </button>
                )}
              </form>

              <hr />

              <h3>Manage Student Records</h3>

              <button
                disabled={busy}
                onClick={async () => {
                  setSearchId('')
                  setFoundStudent(null)
                  setEditingId(null)
                  setForm(emptyStudent)
                  setMessage('')
                  setBusy(true)
                  await loadStudents()
                  setBusy(false)
                }}
              >
                Load All Students
              </button>

              {students.map(student => (
                <div className="student-card" key={student.student_id}>
                  <p><strong>ID:</strong> {student.student_id}</p>
                  <p>
                    <strong>Name:</strong>{' '}
                    {student.full_name || student.name}
                  </p>
                  <p><strong>Email:</strong> {student.email}</p>
                  <p><strong>Program:</strong> {student.program}</p>
                  <p>
                    <strong>CGPA:</strong>{' '}
                    {Number(student.cgpa).toFixed(2)}
                  </p>

                  <button
                    disabled={busy}
                    onClick={() => startEdit(student)}
                  >
                    Edit
                  </button>

                  <button
                    disabled={busy}
                    onClick={() => deleteStudent(student.student_id)}
                  >
                    Delete
                  </button>
                </div>
              ))}
            </section>
          )}

          {/* TEACHER DASHBOARD */}
          {role === 'teacher' && (
            <section>
              <h3>Find by ID</h3>
              {searchForm()}

              {message && (
                <p className="message" role="status">{message}</p>
              )}

              {/* Search result directly below Find by ID */}
              {foundStudent && (
                <>
                  <div className="student-card">
                    <p><strong>ID:</strong> {foundStudent.student_id}</p>
                    <p>
                      <strong>Name:</strong>{' '}
                      {foundStudent.full_name || foundStudent.name}
                    </p>
                    <p><strong>Program:</strong> {foundStudent.program}</p>
                    <p>
                      <strong>Current CGPA:</strong>{' '}
                      {Number(foundStudent.cgpa).toFixed(2)}
                    </p>
                  </div>

                  <h3>Update CGPA</h3>

                  <form onSubmit={updateCgpa}>
                    <p>
                      Updating CGPA for:{' '}
                      {foundStudent.full_name || foundStudent.name}
                    </p>

                    <label>
                      New CGPA (0.00 - 4.00)
                      <input
                        type="number"
                        min="0"
                        max="4"
                        step="0.01"
                        value={cgpa}
                        onChange={e => setCgpa(e.target.value)}
                        required
                      />
                    </label>

                    <button disabled={busy}>
                      Update CGPA
                    </button>
                  </form>
                </>
              )}

              <hr />

              <h3>Export Student Records</h3>

              <button onClick={exportStudents} disabled={busy}>
                Export to TXT File
              </button>
            </section>
          )}
        </>
      )}
    </main>
  )
}

export default App