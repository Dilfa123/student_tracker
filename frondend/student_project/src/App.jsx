import { useEffect, useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [activities, setActivities] = useState([]);
  const [summary, setSummary] = useState({});
  const [formData, setFormData] = useState({
    name: "",
    activity: "",
    hours: ""
  });

  const API = "http://127.0.0.1:5000";

  
  const fetchActivities = async () => {
    try {
      const res = await axios.get(`${API}/activities`);
      setActivities(res.data);
    } catch (err) {
      console.log(err);
    }
  };

  const fetchSummary = async () => {
    try {
      const res = await axios.get(`${API}/summary`);
      setSummary(res.data);
    } catch (err) {
      console.log(err);
    }
  };


  useEffect(() => {
    fetchActivities();
    fetchSummary();
  }, []);

 
  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  
  const handleSubmit = async (e) => {
    e.preventDefault();

    try {
      await axios.post(`${API}/activities`, formData);

      alert("Activity Added");

      setFormData({
        name: "",
        activity: "",
        hours: ""
      });

      fetchActivities();
      fetchSummary();

    } catch (err) {
      alert(err.response?.data?.error);
    }
  };

  
  const deleteActivity = async (id) => {
    try {
      await axios.delete(`${API}/activities/${id}`);

      fetchActivities();
      fetchSummary();

    } catch (err) {
      console.log(err);
    }
  };

  return (
    <div className="container">

      <h1>Student Activity Tracker</h1>

      <form onSubmit={handleSubmit} className="form">

        <input
          type="text"
          name="name"
          placeholder="Student Name"
          value={formData.name}
          onChange={handleChange}
        />

        <input
          type="text"
          name="activity"
          placeholder="Activity"
          value={formData.activity}
          onChange={handleChange}
        />

        <input
          type="number"
          name="hours"
          placeholder="Hours"
          value={formData.hours}
          onChange={handleChange}
        />

        <button type="submit">
          Add Activity
        </button>

      </form>

      <div className="summary">

        <h2>Summary</h2>

        <p>
          Total Entries: {summary.total_entries}
        </p>

        <p>
          Total Hours: {summary.total_hours}
        </p>

        <p>
          Most Active User:
          {" "}
          {summary.most_active_user?.name || "No Data"}
        </p>

      </div>


      <table>

        <thead>
          <tr>
            <th>Name</th>
            <th>Activity</th>
            <th>Hours</th>
            <th>Action</th>
          </tr>
        </thead>

        <tbody>

          {activities.map((item) => (
            <tr key={item.id}>

              <td>{item.name}</td>
              <td>{item.activity}</td>
              <td>{item.hours}</td>

              <td>
                <button
                  onClick={() => deleteActivity(item.id)}
                >
                  Delete
                </button>
              </td>

            </tr>
          ))}

        </tbody>

      </table>

    </div>
  );
}

export default App;