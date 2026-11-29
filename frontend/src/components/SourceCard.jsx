function SourceCard({sources}) {


return (

<div className="source-card">


<h3>
📚 Knowledge Used
</h3>


{
sources.map((source,index)=>(

<div
className="source-item"
key={index}
>

📄 {source}

</div>

))

}


</div>

);


}


export default SourceCard;