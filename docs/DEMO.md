# CricketIQ classroom demonstration

[Open CricketIQ](https://cricketiq-production-435498a7.up.railway.app/?v=19#welcome) and select **Explore Dashboard**. Return to the cover with the CricketIQ logo. Keep the [report](../reports/project_report.md) and [model card](MODEL_CARD.md) open for questions.

## Backup on the prepared laptop

Before leaving for class, verify the local demo with the [combined service commands](PUBLIC.md#runtime-and-reproducibility). Save this URL in a separate tab, http://127.0.0.1:10000/. Use the browser on the same computer and leave PowerShell open. Press Ctrl+C to stop it. The [optional Qwen demo](CHAT.md#launch-from-the-installed-project) runs separately.

## Suggested five-minute sequence

Both presenters should be able to explain every step. This is a rehearsal plan, not a claim about who performed each development task.

1. **Fatima · 0:00–0:50.** “Hamari original Kaggle files mein 1,378 rows hain. Dash ki 866 values unknown theen, is liye unhein zero nahi banaya. Highest aur lowest totals mein kuch matches dono lists se reh jate hain.”
2. **Fatima · 0:50–1:45.** On Overview choose Highest totals, 2023, Multan Sultans and Rawalpindi. “Teen innings ke runs 262 + 244 + 205 hain. Balls 120 + 115 + 120 hain. 711 ko 6 se multiply karke 355 par divide karein to 12.02 aata hai.” Add Quetta as opponent and verify 13.10. Show the match and a player comparison.
3. **Sana · 1:45–2:45.** “Prediction ke liye sir ki clarification ke baad humne Cricsheet ka alag match record liya. 357 mein teen no-results thay. Chaar ties ka recorded winner mila, is liye 354 matches use huay. Toss aur current score input mein nahi hain.” Open Prediction. Swap the teams and show Multan retaining 68.8%.
4. **Sana · 2:45–3:45.** “Pehle 246 games training aur 32 validation ke liye thay. Model ko 278 par dobara fit kar ke last 76 pe evaluate kiya. Forest 38 sahi kar saka aur simple baseline ne 44. Is liye hum isay educational estimate kehte hain.” Explain how previous games feed history.
5. **Both · 3:45–5:00.** Ask the assistant to explain Rashid Khan’s bowling economy, expand the source and show the 6.14 statistic. Ask about Mohammad Irfan and explain the two rows. Ask for PSL 8 equal points and then try the same question for PSL 10. Explain the coverage boundary. Show the model card and tests. Each member should practise a filter change and a metric test independently.

## Individual checks

Each member should reproduce the filter, explain a missing value, show a metric test and explain which earlier matches a forecast may use. Switch roles on the second rehearsal. Use the [viva exercises](VIVA.md).
