import { useState } from 'react'
import './App.css'

function App() {
  const [link, setLink] = useState("http");
  const [feedback, setFeedback] = useState("");
  const [content, setContent] = useState("");
  const [loading, setLoading] = useState(false);
  const [images, setImages] = useState([]);

  const handleUpload =(e)=>{
    const files = Array.from(e.target.files);
    setImages((prev)=>[...prev, ...files]);
    console.log(images);
  }

  const generateUI = async () => {
    if (content === "") {
      alert("Please enter a detailed description to generate UI");
      return;
    }

    const formData = new FormData();
    formData.append('description', content);

    if (images && images.length > 0) {
      images.forEach((img) => {
        formData.append("images", img);
      });
    }

    setLoading(true);
    const response = await fetch('http://localhost:8000/generate_ui', {
      method: 'POST',
      body: formData,
    })

    const data = await response.json();
    console.log(data.link)
    setLink(data.link);
    setContent("")
    setImages([]);
    setLoading(false);
  }

  const generateFeedbackUI = async () => {
    if (feedback === "") {
      alert("Please enter feedback to refine the UI");
      return;
    }

    const formData = new FormData();
    formData.append('feedback', feedback);

    setLoading(true);
    const response = await fetch('http://localhost:8000/refine_ui', {
      method: 'POST',
      body: formData,
    })

    const data = await response.json();
    console.log(data.link)
    setLink(data.link);
    setFeedback("")
    setLoading(false);
  }

  return (
    <>
      <div
        className='w-full h-20 bg-blue-200 text-2xl font-semibold flex justify-center items-center text-violet-600'>UI Generator and Validator (Multi Agent System) </div>
      <div
        className='m-4 rounded-xl bg-blue-100 p-10'>
        <h1
          className='font-semibold text-xl'>Enter a detailed description of the UI you want to generate:</h1>
        <textarea onChange={(e) => setContent(e.target.value)} value={content} name="" placeholder='create a landing with blue background and black text with this...'
          className='w-full h-50 bg-gray-50 m-3 p-5 rounded-xl' id=""></textarea>

        <div className='flex flex-col gap-3 m-2 bg-gray-50 p-5 rounded-lg'>
          <input type='file' accept='image/*' multiple={true} onChange={handleUpload} className='block text-sm bg-green-200 w-1/4 p-1 rounded-lg text-gray-700'/>
          {images.length>0&&<span className='text-green-700 font-medium'>{images.length} image(s) selected</span>}
          <div className='flex'>
            {images.map((img,idx)=>{
              return (
                <img key={idx} src={URL.createObjectURL(img)} alt={`upload-${idx}`} 
                className='w-20 h-20 object-cover m-2 rounded-lg border'/>
              )
            })}
          </div>
        </div>

        <div className='w-full flex justify-center'>
          <button
            onClick={generateUI}
            disabled={loading}
            className={`text-white px-5 py-2 rounded-lg transition-all duration-200 
            ${loading
                ? 'bg-violet-400 cursor-not-allowed'
                : 'bg-violet-600 hover:bg-violet-800'}`}
          >
            {loading ? "Generating..." : "Generate UI"}
          </button>
        </div>
      </div>

      <div className='bg-blue-100 p-2'>
        {loading ? (
          <div className="flex flex-col items-center gap-2">
            <div className="animate-spin rounded-full h-10 w-10 border-t-4 border-b-4 border-blue-500"></div>
            <p className="text-blue-600 font-medium">Generating your UI, please wait...</p>
          </div>
        ) : (
          <h1 className='font-semibold m-4'>Generated Link: <a href={link} className='text-blue-700'>{link}</a></h1>

        )}
      </div>

      {link && link.startsWith("http")&&<>
      <textarea placeholder='Need Changes...' onChange={(e) => setFeedback(e.target.value)} value={feedback} name=""
          className='w-full h-50 bg-gray-50 m-3 p-5 rounded-xl' id=""></textarea>
          <div className='w-full flex justify-center'>
          <button
            onClick={generateFeedbackUI}
            disabled={loading}
            className={`text-white px-5 py-2 rounded-lg transition-all duration-200 
            ${loading
                ? 'bg-violet-400 cursor-not-allowed'
                : 'bg-violet-600 hover:bg-violet-800'}`}
          >
            {loading ? "Generating..." : "Generate UI"}
          </button>
        </div>
        </>
      }
    </>
  )
}

export default App
