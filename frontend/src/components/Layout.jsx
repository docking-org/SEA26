import NavBar from "./NavBar"
import Footer from "./Footer";


export const metadata = {
    title: "SEA - Similarity Ensemble Approach",
    description: "The Similarity Ensemble Approach (SEA) relates proteins based on the set-wise chemical similarity among their ligands.",
  };


export default function Layout({ children }) {
    return (
      <div className="flex flex-col min-h-screen bg-[linear-gradient(to_bottom,rgba(2,16,50,0.65),rgba(2,16,50,0.35)),url('/src/assets/sea-bg.jpg')] bg-cover bg-center bg-no-repeat bg-slate-950 text-white overflow-x-clip">
        <NavBar />
            <main className="px-[100px] py-10 flex-grow">
              <div className="bg-white/10 p-6 rounded-lg shadow-md backdrop-blur-md border border-white/20">
                {children}
              </div>
            </main>
        <Footer />
      </div>
    )
  }