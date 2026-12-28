// Decorative line art. No chart or data marks are drawn here.
export default function Stadium() {
  return <svg className="stadium" viewBox="0 0 680 180" preserveAspectRatio="xMaxYMax meet" aria-hidden="true" focusable="false">
    <defs>
      <radialGradient id="halo"><stop stopColor="#b6ffe0" stopOpacity=".34"/><stop offset="1" stopColor="#75ffcd" stopOpacity="0"/></radialGradient>
      <linearGradient id="beam" x2=".35" y2="1"><stop stopColor="#ccffb0" stopOpacity=".16"/><stop offset="1" stopColor="#b9ffe7" stopOpacity="0"/></linearGradient>
      <linearGradient id="flight"><stop stopColor="#c9ff85" stopOpacity="0"/><stop offset="1" stopColor="#d2ff95"/></linearGradient>
      <pattern id="lights" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="2" fill="#e4ffdb"/></pattern>
      <pattern id="crowd" width="27" height="12" patternUnits="userSpaceOnUse">
        <path d="M2 2h2m5 2h1m9-2h3M6 9h3m6-2h2m7 3h1" stroke="#90ded0" strokeWidth="1.5" opacity=".38"/>
      </pattern>
      <g id="tower">
        <path d="M-6 111L-3 0H3L6 111M-5 88L5 71L-4 55L4 41L-3 27L3 13M5 88L-5 71L4 55L-4 41L3 27L-3 13" stroke="#79c5ba" strokeWidth="1.3" opacity=".7" fill="none"/>
        <path d="M-22 0L-185 129H22L24 0Z" fill="url(#beam)"/>
        <ellipse rx="93" ry="69" fill="url(#halo)"/>
        <rect x="-25" y="-13" width="50" height="26" rx="2" stroke="#ade3d2" fill="url(#lights)"/>
      </g>
    </defs>
    <use href="#tower" transform="translate(202 91) scale(.55) rotate(12)"/>
    <use href="#tower" transform="translate(392 75) scale(.78) rotate(-12)"/>
    <use href="#tower" transform="translate(603 39) rotate(-14)"/>
    <path d="M15 154Q405 129 680 62V180H15" fill="#084842"/>
    <path d="M15 154Q405 129 680 62V180H15" fill="url(#crowd)"/>
    {[0,5,23,26,46].map(d=><path key={d} d={`M15 154Q405 129 680 62`} transform={`translate(0 `+d+`)`} stroke="#60aa9b" strokeWidth={d===23?3:1} opacity=".55" fill="none"/>)}
    <path d="M0 156Q355 131 680 39L680 62Q405 129 0 156" fill="#65b6a9" opacity=".24"/>
    {Array.from({length:19},(_,i)=>{
      const x = i*24+220, y=154-.065*(x-15)-.00011*(x-15)**2
      return <path key={i} d={`M`+x+' '+y+'l14 -'+i*1.15} stroke="#98d3c5" opacity=".36"/>
    })}
    <path d="M2 158Q330 138 680 39" stroke="#8ddace" fill="none"/>
    <g stroke="url(#flight)" fill="none">
      <path d="M40 146 Q238 -5 487 48" strokeWidth="2.2"/>
      <path d="M114 120 Q264 8 487 49" strokeDasharray="5 6" opacity=".74"/>
      <path d="M113 86 Q292 -13 487 46" opacity=".6"/>
    </g>
    <g transform="translate(487 48) rotate(32)">
      <circle r="15" fill="#c9fb72"/><path d="M0 -15V15" stroke="#10534a" strokeWidth="2"/>
      <path d="M-3 -13V13M3 -13V13" stroke="#10534a" strokeDasharray="2 1.5"/>
    </g>
  </svg>
}
