import {
Chart as ChartJS,
CategoryScale,
LinearScale,
PointElement,
LineElement,
Title,
Tooltip,
Legend
} from "chart.js";

import { Line } from "react-chartjs-2";

ChartJS.register(
CategoryScale,
LinearScale,
PointElement,
LineElement,
Title,
Tooltip,
Legend
);

function TrafficChart(){

const data={

labels:["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],

datasets:[

{

label:"Network Traffic",

data:[220,310,450,520,480,620,700],

borderColor:"#2563EB",

backgroundColor:"#93C5FD"

}

]

};

return(

<div className="card shadow mt-4">

<div className="card-body">

<h5>Network Traffic Analysis</h5>

<Line data={data}/>

</div>

</div>

)

}

export default TrafficChart;