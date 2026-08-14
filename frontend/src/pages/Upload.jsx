{result && (

<div className="card mt-4 p-3">

    <h3>Dataset Summary</h3>

    <p><strong>Filename:</strong> {result.dataset.filename}</p>

    <p><strong>File Size:</strong> {result.dataset.size} bytes</p>

    <p><strong>Total Rows:</strong> {result.dataset.rows}</p>

    <p><strong>Total Columns:</strong> {result.dataset.columns}</p>

    <h5>Columns</h5>

    <ul>

        {result.dataset.header_names.map((item,index)=>(

            <li key={index}>{item}</li>

        ))}

    </ul>

</div>

)}