import {
Chart as ChartJS,
ArcElement,
Tooltip,
Legend
} from "chart.js";

import { Pie } from "react-chartjs-2";

ChartJS.register(
ArcElement,
Tooltip,
Legend
);

function AttackChart(){

const data={

labels:["DDoS","Port Scan","SQL Injection","Bot"],

datasets:[

{

data:[35,25,20,20],

backgroundColor:[

"#EF4444",

"#3B82F6",

"#F59E0B",

"#22C55E"

]

}

]

};

return(

<div className="card shadow mt-4">

<div className="card-body">

<h5>Attack Distribution</h5>

<Pie data={data}/>

</div>

</div>

)

}

export default AttackChart;