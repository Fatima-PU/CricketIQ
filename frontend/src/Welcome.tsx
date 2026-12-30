import { ArrowRight } from 'lucide-react'
import './welcome.css'

export default function Welcome() {
  return <main className="iqIntro" id="welcome" aria-labelledby="project-name">
    <div className="iqCover">
      <div className="iqUniversity">
        <img src="/pu-crest.png" alt="" />
        <div>
          <p>University of the Punjab</p>
          <span>MS Data Science <b aria-hidden="true">|</b> Fall 2026</span>
        </div>
      </div>
      <div className="iqProject">
        <p className="iqCourse"><span>DS-522 <b>—</b> Tools and Techniques in Data Science</span></p>
        <h1 id="project-name" tabIndex={-1}>
          <img src="/mark.svg" alt="" />
          <span>Cricket<span>IQ</span></span>
        </h1>
        <p className="iqSubtitle">AI-Powered Pakistan Super League Analytics Platform</p>
        <p className="iqDescription">Interactive Cricket Analytics, Machine Learning-Based Match Predictions and an Intelligent RAG-Powered Cricket Assistant.</p>
      </div>
      <div className="iqCredits">
        <section>
          <h2>Project Members</h2>
          <div className="iqMembers">
            <p>Fatima Ali<small>MSDSF26A002</small></p>
            <p>Sana Ahmed<small>MSDSF26M023</small></p>
          </div>
        </section>
        <section>
          <h2>Supervised By</h2>
          <p>Dr. Muhammad Nadeem Majeed</p>
        </section>
      </div>
      <a className="iqExplore" href="#dashboard">Explore Dashboard <ArrowRight size={20} aria-hidden="true"/></a>
    </div>
  </main>
}
