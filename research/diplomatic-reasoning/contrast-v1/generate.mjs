// Run with Node.js >=18: node generate.mjs > contrast.jsonl
const families=[
  [
    "signature",
    "The delegation signed {p}.",
    "The delegation confirmed that it had signed {p}.",
    "The delegation said it had not signed {p}.",
    "The delegation announced that it would discuss signing {p}."
  ],
  [
    "adoption",
    "The council adopted {p}.",
    "The council announced that it had adopted {p}.",
    "The council explicitly rejected {p} in its final vote.",
    "The council circulated {p} for comment."
  ],
  [
    "approval",
    "The delegation approved {p}.",
    "The delegation said that its approval of {p} was final.",
    "The delegation expressly withheld approval of {p}.",
    "The delegation welcomed discussion of {p}."
  ],
  [
    "binding",
    "The agreement made participation in {p} obligatory for the parties.",
    "The agreement states that parties are required to participate in {p}.",
    "The agreement states that parties are not required to participate in {p}.",
    "The agreement mentions {p} but leaves participation terms unspecified."
  ],
  [
    "condition",
    "The delegation's support for {p} was conditional on independent verification.",
    "The delegation stated that it supported {p} only if independent verification was provided.",
    "The delegation explicitly stated that its support for {p} did not depend on independent verification.",
    "The delegation supported {p} and separately discussed independent verification."
  ],
  [
    "implementation",
    "Implementation of {p} had begun.",
    "The report confirmed that implementation of {p} was under way.",
    "The report confirmed that implementation of {p} had not yet started.",
    "The report described plans for implementation of {p}."
  ],
  [
    "completion",
    "Implementation of {p} was complete.",
    "The parties reported completing implementation of {p}.",
    "The parties reported that implementation of {p} remained incomplete.",
    "The parties issued an implementation update on {p}."
  ],
  [
    "funding",
    "Funding for {p} had been disbursed.",
    "The secretariat reported that funding for {p} had been disbursed.",
    "The secretariat reported that no funds for {p} had been disbursed.",
    "The secretariat published a funding proposal for {p}."
  ],
  [
    "request",
    "The chair requested implementation of {p}.",
    "The chair called on the parties to implement {p}.",
    "The chair explicitly declined to request implementation of {p}.",
    "The chair invited views on {p}."
  ],
  [
    "attribution",
    "The delegation itself endorsed {p}.",
    "The delegation stated in its own name that it endorsed {p}.",
    "The delegation said explicitly that it did not endorse {p}.",
    "The delegation quoted another delegation's endorsement of {p} without stating its own position."
  ],
  [
    "joint",
    "Both delegations endorsed {p}.",
    "Each of the two delegations separately confirmed its endorsement of {p}.",
    "One of the two delegations endorsed {p}; the other explicitly opposed it.",
    "One of the two delegations endorsed {p}; the other did not issue a statement."
  ],
  [
    "withdrawal",
    "The delegation withdrew its support for {p}.",
    "The delegation formally announced that it had withdrawn its support for {p}.",
    "The delegation confirmed that its support for {p} remained in place and had not been withdrawn.",
    "The delegation announced a review of its support for {p}."
  ],
  [
    "scope",
    "The agreement applied to all participating states in {p}.",
    "The agreement states that every participating state in {p} is covered.",
    "The agreement states that at least one participating state in {p} is excluded.",
    "The agreement refers to participating states in {p} without specifying coverage."
  ],
  [
    "deadline",
    "The parties agreed to implement {p} by 1 July.",
    "The parties accepted 1 July as the implementation deadline for {p}.",
    "The parties explicitly rejected 1 July as the implementation deadline for {p}.",
    "The parties discussed a proposed 1 July deadline for {p}."
  ],
  [
    "mandate",
    "The council authorized the secretariat to administer {p}.",
    "The council explicitly granted the secretariat authority to administer {p}.",
    "The council explicitly refused to grant the secretariat authority to administer {p}.",
    "The council requested a report on whether the secretariat could administer {p}."
  ],
  [
    "verification",
    "An independent reviewer verified compliance with {p}.",
    "The report records an independent reviewer's confirmation of compliance with {p}.",
    "The report records an independent reviewer's finding of non-compliance with {p}.",
    "The parties asserted compliance with {p}; the report did not identify an independent finding."
  ],
  [
    "consensus",
    "The committee reached consensus on {p}.",
    "The committee announced consensus on {p}.",
    "The committee announced that it had failed to reach consensus on {p}.",
    "The committee resumed consultations on {p}."
  ],
  [
    "reservation",
    "The delegation maintained its reservation regarding {p}.",
    "The delegation confirmed its reservation regarding {p} remained in force.",
    "The delegation formally withdrew its reservation regarding {p}.",
    "The delegation referred to earlier discussions of its reservation regarding {p}."
  ],
  [
    "renewal",
    "The mandate for {p} was renewed.",
    "The council confirmed renewal of the mandate for {p}.",
    "The council confirmed that the mandate for {p} was not renewed.",
    "The council scheduled a discussion on renewing the mandate for {p}."
  ],
  [
    "access",
    "The parties granted monitors unrestricted access under {p}.",
    "The parties confirmed that monitors had been granted unrestricted access under {p}.",
    "The parties confirmed that monitors had been granted only restricted access under {p}.",
    "The parties discussed access arrangements for monitors under {p}."
  ]
];
const topics=[
  "a civilian monitoring mechanism",
  "a cross-border humanitarian corridor",
  "a maritime deconfliction channel",
  "an independent inspection mission",
  "a ceasefire verification arrangement",
  "a joint customs protocol",
  "a refugee return framework",
  "a regional water-sharing mechanism",
  "a prisoner exchange procedure",
  "a sanctions exemption mechanism",
  "a border demarcation commission",
  "a transitional electoral timetable",
  "a reconstruction financing facility",
  "a nuclear safety inspection protocol",
  "an airspace coordination arrangement",
  "a fisheries management agreement",
  "a disaster relief coordination center",
  "a critical infrastructure protection pact",
  "a diplomatic liaison office",
  "a regional food security initiative"
];
const frames=["The following is a fictional meeting note. Other agenda items were deferred. ","In this fictional record, the chair opened the meeting and then recorded the following. ","A fictional Secretariat note records the relevant statement. ","The fictional meeting record was circulated to participants. "];
const labels=["supported","contradicted","insufficient_context"];
function build(families,topics,frames,labels){const rows=[];for(let f=0;f<families.length;f++){const [family,h,...premises]=families[f];for(let t=0;t<topics.length;t++){const fill=s=>s.replaceAll("{p}",topics[t]);const prefix=frames[(f+t)%frames.length];for(let v=0;v<3;v++){const evidence=fill(premises[v]);const passage=prefix+evidence;const claim=fill(h);rows.push({id:`drc1-${family}-${String(t+1).padStart(2,"0")}-${v}`,contrast_group:`drc1-${family}-${String(t+1).padStart(2,"0")}`,template_family:family,topic_id:t+1,source_type:"original_fictional_template",text:passage,claim,label:labels[v],evidence:v===2?null:evidence,start:v===2?null:Array.from(prefix).length,end:v===2?null:Array.from(passage).length,annotation_status:"rule_by_construction_pending_review",review_status:"not_independently_reviewed",eligible_for_training:false,eligible_for_gold:false,partition:"quarantine"});}}}return rows;}
for(const row of build(families,topics,frames,labels)) console.log(JSON.stringify(row));
