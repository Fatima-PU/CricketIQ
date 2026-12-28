import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { number, rate } from './api.ts'
import type { Data } from './api.ts'

type Point = Data['timeline'][number]
function Tip({point}: {point?: Point}) {
  if (!point) return null
  return <div className="tooltip">
    <b>{point.year} · {point.innings} listed innings</b>
    {point.innings ? <><strong>{rate(point.rate)} runs per over</strong>
    <span>{number(point.runs)} runs · {number(point.balls)} legal balls</span></> : 'No listed score'}
  </div>
}

export default function Chart({ points, year, metric }: {
  points: Point[], year?: number | null, metric: 'rate' | 'runs'
}) {
  const isRate = metric === 'rate'
  const label = isRate ? 'Runs per over' : 'Team runs'
  return (
    <div className="plot">
      <ResponsiveContainer width="100%" height="100%" minWidth={0}>
        <AreaChart data={points} margin={{top:14,right:23,left:0,bottom:0}}
          title={label+' by calendar year'} accessibilityLayer>
          <defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#10b683" stopOpacity={.29}/>
            <stop offset="100%" stopColor="#10b683" stopOpacity={.012}/>
          </linearGradient></defs>
          <CartesianGrid stroke="#dce6e3" strokeDasharray="4 4" vertical={false}/>
          <XAxis dataKey="year" tickLine={false} axisLine={false} minTickGap={11}
            interval="preserveStartEnd" tickMargin={11} height={36} tick={{fill:'#536768',fontSize:12}}/>
          <YAxis tickLine={false} axisLine={false} width={56} tickMargin={10}
            domain={isRate?['auto','auto']:[0,'auto']} tick={{fill:'#536768',fontSize:12}} tickFormatter={number}/>
          <Tooltip isAnimationActive={false} filterNull={false}
            cursor={{stroke:'#537e73',strokeDasharray:'4 4'}}
            content={({active,payload})=>active ? <Tip point={payload?.[0]?.payload}/> : null}/>
          <Area dataKey={metric} name={label} isAnimationActive={false} connectNulls={false}
            type="linear" stroke="#008367" fill="url(#area)" strokeWidth={3}
            activeDot={{r:6,fill:'#006d59',stroke:'#fff',strokeWidth:2}}
            dot={(props:{cx?:number;cy?:number;payload:Point})=>{
              const {cx,cy,payload:p}=props
              if (p[metric]==null) return <g key={p.year}/>
              return <circle key={p.year} cx={cx} cy={cy} r={year===p.year?6:4}
                fill={year===p.year?'#c5f778':'white'} stroke="#008367" strokeWidth={2.3}/>
            }}/>
        </AreaChart>
      </ResponsiveContainer>
    </div>
  )
}
