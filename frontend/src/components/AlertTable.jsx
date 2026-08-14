function AlertTable() {

  return (

    <div className="card mt-4 shadow">

      <div className="card-header">

        Recent Threat Alerts

      </div>

      <table className="table">

        <thead>

          <tr>

            <th>Time</th>

            <th>Source IP</th>

            <th>Attack</th>

            <th>Severity</th>

            <th>Status</th>

          </tr>

        </thead>

        <tbody>

          <tr>

            <td>09:45</td>

            <td>192.168.1.25</td>

            <td>DDoS</td>

            <td className="text-danger">

              High

            </td>

            <td>

              Blocked

            </td>

          </tr>

          <tr>

            <td>10:10</td>

            <td>10.0.0.12</td>

            <td>Port Scan</td>

            <td className="text-warning">

              Medium

            </td>

            <td>

              Investigating

            </td>

          </tr>

          <tr>

            <td>10:35</td>

            <td>172.16.5.2</td>

            <td>SQL Injection</td>

            <td className="text-danger">

              Critical

            </td>

            <td>

              Active

            </td>

          </tr>

        </tbody>

      </table>

    </div>

  );

}

export default AlertTable;