import React, { useState } from "react";

import {
  MapContainer,
  TileLayer,
  Polyline,
  Marker,
  Popup,
} from "react-leaflet";

import L from "leaflet";
import "leaflet/dist/leaflet.css";

import {
  Navigation,
  Leaf,
  Zap,
  Shield,
  ArrowRight,
} from "lucide-react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import { useTrafficStore } from "../../store/useTrafficStore";


const nodeCoords: Record<string,[number,number]> = {

  INT_01:[23.0225,72.5714],

  INT_02:[23.0276,72.5063],

  INT_03:[23.0308,72.5305],

  INT_04:[23.0488,72.5150],

  INT_05:[23.0289,72.6014],

  INT_06:[23.0380,72.5665],

};



const startIcon = L.divIcon({

html:`

<div style="
width:22px;
height:22px;
background:#22c55e;
border-radius:50%;
border:3px solid white;
">
</div>

`,

className:""

});



const destinationIcon = L.divIcon({

html:`

<div style="
width:22px;
height:22px;
background:#ef4444;
border-radius:50%;
border:3px solid white;
">
</div>

`,

className:""

});





export const EcoRoutingPage:React.FC =()=>{


const {
routeData,
requestRoute
}=useTrafficStore();



const [source,setSource]=useState("INT_01");

const [destination,setDestination]=useState("INT_04");

const [vehicleClass,setVehicleClass]=useState("CAR");

const [loading,setLoading]=useState(false);



const handleCalculate=async(
e:React.FormEvent
)=>{

e.preventDefault();

setLoading(true);


try{

await requestRoute(
source,
destination,
vehicleClass as any
);

}
finally{

setLoading(false);

}


};




const routes = routeData?.routes || [

{
route_type:"Fastest",
rank:1,
algorithm_used:"A*",
path_nodes:[
"INT_01",
"INT_03",
"INT_04"
],
total_distance_km:1.8,
total_travel_time_minutes:1.9,
total_co2_emissions_grams:296.84,
eco_score:67
},


{
route_type:"Eco",
rank:2,
algorithm_used:"Dijkstra",
path_nodes:[
"INT_01",
"INT_02",
"INT_06",
"INT_04"
],
total_distance_km:2.3,
total_travel_time_minutes:2.4,
total_co2_emissions_grams:268.42,
eco_score:76
},


{
route_type:"Balanced",
rank:3,
algorithm_used:"A*",
path_nodes:[
"INT_01",
"INT_02",
"INT_04"
],
total_distance_km:1.8,
total_travel_time_minutes:2.6,
total_co2_emissions_grams:284,
eco_score:68
}

];



const fastest =
routes.find(
r=>r.route_type==="Fastest"
);



const eco =
routes.find(
r=>r.route_type==="Eco"
);
const fastestRoute =
routes.find(
(route)=>route.route_type === "Fastest"
);

const ecoRoute =
routes.find(
(route)=>route.route_type === "Eco"
);


const fastestCoordinates =
(
  fastestRoute?.path_nodes
    .map((node)=>nodeCoords[node])
    .filter(Boolean) ?? []
) as [number, number][];



const ecoCoordinates =
(
  ecoRoute?.path_nodes
    .map((node)=>nodeCoords[node])
    .filter(Boolean) ?? []
) as [number, number][];



const chartData =
routes.map(r=>({

name:r.route_type,

co2:r.total_co2_emissions_grams

}));

return (

<div className="h-[calc(100vh-4rem)] p-6 space-y-6 overflow-y-auto">


{/* ROUTE PLANNER */}

<div className="glass-panel p-6 rounded-2xl border border-slate-800">


<div className="flex items-center gap-2 mb-5">

<Navigation className="text-cyan-400"/>

<h3 className="text-white font-bold text-lg">

Eco Route Engine Planner

</h3>

</div>



<form

onSubmit={handleCalculate}

className="grid grid-cols-1 md:grid-cols-4 gap-4"

>



<div>

<label className="text-xs text-slate-400">

Source

</label>


<select

value={source}

onChange={(e)=>setSource(e.target.value)}

className="w-full mt-1 bg-slate-900 border border-slate-700 rounded-xl p-3 text-white"

>


<option value="INT_01">
INT_01 - Nehru Bridge
</option>

<option value="INT_02">
INT_02 - Iskcon Road
</option>

<option value="INT_03">
INT_03 - Shivranjani
</option>

<option value="INT_04">
INT_04 - SG Highway
</option>

<option value="INT_05">
INT_05 - Kalupur
</option>

<option value="INT_06">
INT_06 - Stadium
</option>


</select>


</div>





<div>


<label className="text-xs text-slate-400">

Destination

</label>



<select

value={destination}

onChange={(e)=>setDestination(e.target.value)}

className="w-full mt-1 bg-slate-900 border border-slate-700 rounded-xl p-3 text-white"

>


<option value="INT_04">
INT_04 - SG Highway
</option>


<option value="INT_05">
INT_05 - Kalupur
</option>


<option value="INT_06">
INT_06 - Stadium
</option>



</select>


</div>






<div>


<label className="text-xs text-slate-400">

Vehicle

</label>


<select

value={vehicleClass}

onChange={(e)=>setVehicleClass(e.target.value)}

className="w-full mt-1 bg-slate-900 border border-slate-700 rounded-xl p-3 text-white"

>


<option value="CAR">
Car
</option>


<option value="EV">
Electric Vehicle
</option>


<option value="BUS">
Bus
</option>


<option value="TRUCK">
Truck
</option>



</select>


</div>






<div className="flex items-end">


<button

disabled={loading}

className="w-full bg-cyan-600 hover:bg-cyan-500 text-white rounded-xl p-3 font-bold"

>


{loading ? "Calculating..." : "Find Route"}


<ArrowRight className="inline ml-2 w-4 h-4"/>


</button>


</div>




</form>



</div>





{/* MAP */}


<div className="glass-panel rounded-2xl border border-slate-800 overflow-hidden h-[420px]">


<MapContainer

center={[23.032,72.55]}

zoom={13}

className="h-full w-full"

zoomControl={false}

>


<TileLayer

url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"

/>



{
fastestCoordinates.length>1 &&

<Polyline

positions={fastestCoordinates}

pathOptions={{

color:"#0284c7",

weight:6

}}

/>

}



{
ecoCoordinates.length>1 &&

<Polyline

positions={ecoCoordinates}

pathOptions={{

color:"#22c55e",

weight:6,

dashArray:"10 10"

}}

/>

}




{
fastestCoordinates[0] &&

<Marker

position={fastestCoordinates[0]}

icon={startIcon}

>

<Popup>

Start Point

</Popup>

</Marker>

}




{
fastestCoordinates.length>0 &&

<Marker

position={
fastestCoordinates[
fastestCoordinates.length-1
]
}

icon={destinationIcon}

>


<Popup>

Destination

</Popup>


</Marker>


}



</MapContainer>


</div>





{/* ROUTE CARDS */}

<div className="grid grid-cols-1 lg:grid-cols-3 gap-6">


{
routes.map((route)=>{


const icon =

route.route_type==="Eco"

?

<Leaf className="text-green-400"/>

:

route.route_type==="Fastest"

?

<Zap className="text-yellow-400"/>

:

<Shield className="text-blue-400"/>



return (

<div

key={route.route_type}

className="glass-panel p-5 rounded-2xl border border-slate-800"

>


<div className="flex justify-between items-center">


<div className="flex gap-2 items-center">


{icon}


<h3 className="text-white font-bold">

{route.route_type}

</h3>


</div>



<span className="text-xs text-slate-400">

{route.algorithm_used}

</span>


</div>




<p className="text-slate-400 mt-4 text-sm">

Path

</p>


<p className="text-cyan-400 font-mono">

{route.path_nodes.join(" → ")}

</p>




<div className="grid grid-cols-2 gap-3 mt-5">


<div className="bg-slate-900 p-3 rounded-xl">

<p className="text-xs text-slate-400">
ETA
</p>

<p className="text-white">

{route.total_travel_time_minutes} min

</p>


</div>



<div className="bg-slate-900 p-3 rounded-xl">

<p className="text-xs text-slate-400">
Distance
</p>

<p className="text-white">

{route.total_distance_km} km

</p>


</div>



<div className="bg-slate-900 p-3 rounded-xl">

<p className="text-xs text-slate-400">
CO₂
</p>

<p className="text-green-400">

{route.total_co2_emissions_grams} g

</p>


</div>



<div className="bg-slate-900 p-3 rounded-xl">

<p className="text-xs text-slate-400">
Eco Score
</p>

<p className="text-green-400">

{route.eco_score}

</p>


</div>


</div>


</div>


)


})


}



</div>
{/* CO2 CHART */}

<div className="glass-panel p-6 rounded-2xl border border-slate-800 h-72">


<h3 className="text-white font-bold mb-4">

CO₂ Emission Comparison

</h3>



<ResponsiveContainer
width="100%"
height="80%"
>


<BarChart data={chartData}>


<XAxis

dataKey="name"

/>


<YAxis />


<Tooltip />


<Bar

dataKey="co2"

fill="#10b981"

/>


</BarChart>


</ResponsiveContainer>


</div>



</div>

);

};