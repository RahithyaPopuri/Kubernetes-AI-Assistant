function StatusBadge({severity}) {


let icon="🟢";
let text="Healthy";



if(severity==="warning"){

icon="🟡";
text="Warning";

}



if(severity==="critical"){

icon="🔴";
text="Critical";

}



return (

<div className={`status ${severity}`}>

{icon} {text}

</div>

);


}


export default StatusBadge;