import { useParams } from 'react-router-dom'
import { Heading, State } from './shared.jsx'
import { useData } from './data.js'

export function AcademicTables({ courses, attendance, marks }) {
  return <div className="stack">
    {courses && <section className="panel"><h2>Enrolled courses</h2>{courses.length ? <div className="table-wrap"><table><thead><tr><th>Code</th><th>Course</th><th>Credits</th><th>Semester</th></tr></thead><tbody>{courses.map(({ enrollment_id, course }) => <tr key={enrollment_id}><td className="mono">{course.code}</td><td>{course.title}</td><td>{course.credits}</td><td>{course.semester}</td></tr>)}</tbody></table></div> : <p className="muted">No courses yet.</p>}</section>}
    {attendance && <section className="panel"><h2>Attendance</h2>{attendance.length ? <div className="table-wrap"><table><thead><tr><th>Course</th><th>Classes held</th><th>Present</th><th>Attendance</th><th>Status</th></tr></thead><tbody>{attendance.map(a => <tr key={a.course.id}><td>{a.course.code} · {a.course.title}</td><td>{a.classes_held}</td><td>{a.present}</td><td>{a.percentage === null ? 'No classes yet' : `${a.percentage.toFixed(1)}%`}</td><td>{a.is_low ? <span className="badge low">Low</span> : '—'}</td></tr>)}</tbody></table></div> : <p className="muted">No attendance yet.</p>}</section>}
    {marks && <section className="panel"><h2>Marks and grades</h2>{marks.length ? <div className="table-wrap"><table><thead><tr><th>Course</th><th>Internal 1</th><th>Internal 2</th><th>Assignment</th><th>Final</th><th>Result</th></tr></thead><tbody>{marks.map(m => <tr key={m.course.id}><td>{m.course.code} · {m.course.title}</td>{['internal_1', 'internal_2', 'assignment', 'final'].map(key => <td key={key}>{m.marks[key] ? `${m.marks[key].obtained} / ${m.marks[key].max}` : '—'}</td>)}<td>{m.grade ? `${m.percentage.toFixed(1)}% · ${m.grade}` : '—'}</td></tr>)}</tbody></table></div> : <p className="muted">No marks yet.</p>}</section>}
  </div>
}

export function Profile({ student }) {
  return <div className="panel"><div className="profile-head"><div className="avatar">{student.first_name[0]}{student.last_name[0]}</div><div><h2>{student.first_name} {student.last_name}</h2><p className="muted">{student.roll_number} · {student.department.name}</p></div><span className={`badge ${student.status}`}>{student.status}</span></div><div className="detail-grid">{[['Email', student.email], ['Department', student.department.name], ['Semester', student.semester], ['Admission year', student.admission_year], ['Date of birth', student.dob], ['Gender', student.gender], ['Phone', student.phone || '—'], ['Address', student.address || '—']].map(([key, value]) => <div key={key}><span>{key}</span><strong>{value}</strong></div>)}</div></div>
}

export function Portal({ section: fixed }) {
  const params = useParams(), section = fixed || params.section
  const state = useData(`/me/${section}`)
  const title = { profile: 'My profile', courses: 'My courses', attendance: 'My attendance', marks: 'My results' }[section]
  if (!title) return <p>Page not found.</p>
  return <><Heading eyebrow="STUDENT PORTAL" title={title} description="Your academic information at a glance." /><State {...state} />{state.data && (section === 'profile' ? <Profile student={state.data.data} /> : <AcademicTables {...{ [section]: state.data.data }} />)}</>
}
