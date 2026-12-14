# shared timeline / content for the exhibition-proposal reel
TEMPO=1.06; LEAD=0.3
def f(t): return t/TEMPO+LEAD
END_VO=f(65.23)
TOTAL=64.8
P={ # wall_top, wall_bottom, table, tint
 "sand":((240,232,221),(226,212,195),(214,197,176),(176,132,88)),
 "peach":((249,232,218),(240,212,191),(232,196,170),(214,112,62)),
 "sky":((226,234,247),(206,219,240),(190,205,232),(70,105,190)),
 "blush":((249,226,233),(240,205,216),(230,186,200),(200,80,120)),
 "sage":((229,238,228),(208,224,207),(190,210,189),(80,135,95)),
 "navy":((44,50,68),(28,32,44),(56,62,80),(222,184,96)),
 "lilac":((236,231,248),(220,211,242),(204,192,232),(120,95,190)),
 "steel":((225,233,239),(203,216,226),(186,201,214),(60,105,135)),
 "butter":((248,241,214),(238,226,184),(226,210,160),(184,140,30)),
 "coral":((250,226,219),(242,203,192),(232,184,170),(210,90,65)),
 "mint":((222,242,238),(197,229,223),(178,214,206),(40,140,125)),
 "slate":((232,232,238),(212,212,222),(196,196,208),(90,95,125)),
}
# name, start, end, palette, objects
S=[
 ("cover",0.0,2.5,"sand",["📂","📄","🖼️","📍","💰","📅"]),
 ("intro",2.5,f(10.95),"sand",["🎯","💡","👥","🧰","🚚"]),
 ("s1",f(10.95),f(14.25),"peach",["📄","✏️","🏷️","📝","📎","🖋️"]),
 ("s2",f(14.25),f(18.15),"sky",["💡","🧠","📚","🔍","✨","🗝️"]),
 ("s3",f(18.15),f(22.05),"blush",["👥","👁️","🎧","🚶","❤️","🎟️"]),
 ("s4",f(22.05),f(27.8),"sage",["🖼️","🎨","🖌️","🗿","📋","✅","🖼️"]),
 ("exec",f(27.8),f(29.95),"navy",["⚙️","⚙️","⚙️"]),
 ("s5",f(29.95),f(35.25),"lilac",["📍","📅","🏛️","⏳","🤝","🎤"]),
 ("s6",f(35.25),f(41.55),"steel",["📦","🚚","🛡️","🔒","🔦","🧰","✈️","📐"]),
 ("s7",f(41.55),f(46.75),"butter",["💰","🧮","📊","🪙","💳","❔"]),
 ("s8",f(46.75),f(49.45),"coral",["📣","📱","🎟️","📈","✉️","🏷️"]),
 ("s9",f(49.45),f(54.6),"mint",["🗓️","⏰","✅","👤","🔀","📌"]),
 ("s10",f(54.6),f(57.85),"slate",["⚠️","☂️","🛡️","🧯","📉","🔧"]),
 ("outro",f(57.85),61.9,"sand",["💡","📂","🔍","⚖️","🤝"]),
 ("final",61.9,TOTAL,"sand",["📄","🖼️","📍","💰","📅","🛡️","📊","⏰"]),
]
HEAD={
 "s1":("Working Title and One-Sentence Summary","العنوان المبدئي وملخّص في جملة واحدة"),
 "s2":("Curatorial Idea and Project Relevance","الفكرة القيّمية وأهمية المشروع"),
 "s3":("Target Audience and Visitor Experience","الجمهور المستهدف وتجربة الزائر"),
 "s4":("Preliminary Artists and Artwork List","القائمة الأولية للفنانين والأعمال الفنية"),
 "s5":("Venue, Dates, Duration and Partners","المكان والتواريخ والمدة والشركاء"),
 "s6":("Display Method, Technical Needs, Transport, Insurance and Security","طريقة العرض والمتطلبات التقنية والنقل والتأمين والأمن"),
 "s7":("Budget, Funding and Uncertainties","الميزانية والتمويل والعوامل غير المؤكدة"),
 "s8":("Marketing, Sales or Audience Development","التسويق أو المبيعات أو تنمية الجمهور"),
 "s9":("Timeline, Responsibilities and Decision Points","الجدول الزمني والمسؤوليات ونقاط القرار"),
 "s10":("Main Risks and Mitigation Plan","المخاطر الرئيسية وخطة الحدّ منها"),
}
# intro chips: (orig word time, EN, AR)
INTRO=[(2.8,"WHAT","ماذا؟"),(4.6,"WHY","لماذا؟"),(6.5,"WHO","مَن؟"),(7.7,"NEEDS","المتطلبات"),(9.0,"HOW","كيف؟")]
INTRO_POS=[(540,640),(850,840),(730,1160),(350,1160),(230,840)]
OUTRO=[(62.4,"UNDERSTAND","الفهم"),(63.4,"EVALUATE","التقييم"),(64.4,"SUPPORT","الدعم")]
OUTRO_POS=[(220,930),(540,980),(860,930)]
SUBS=[ # (orig start,end, EN, AR)
 (0.0,2.75,"An exhibition proposal should help the reader understand","يجب أن يساعد مقترح المعرض القارئ على فهم"),
 (2.75,6.45,"what the project is, why it deserves to happen,","ما هو المشروع، ولماذا يستحق أن يُنفَّذ،"),
 (6.45,10.6,"who is involved, what it requires and how it will be delivered.","ومَن يشارك فيه، وما يتطلّبه، وكيف سيُنفَّذ."),
 (11.0,14.2,"Begin with a working title and a one-sentence summary.","ابدأ بعنوان مبدئي وملخّص في جملة واحدة."),
 (14.2,18.1,"Explain the curatorial idea and why the project matters.","اشرح الفكرة القيّمية ولماذا يُعدّ المشروع مهمًّا."),
 (18.1,22.0,"Define the primary audience and the experience you want to create.","حدّد الجمهور الأساسي والتجربة التي تريد صنعها."),
 (22.0,24.7,"Include a preliminary list of artists and artworks,","أدرِج قائمة أولية بالفنانين والأعمال الفنية،"),
 (24.7,27.6,"with a clear reason for every selection.","مع سبب واضح لكل اختيار."),
 (27.95,29.9,"Then moving to execution:","ثم انتقل إلى التنفيذ:"),
 (29.95,32.5,"venue, dates, duration,","المكان، والتواريخ، والمدة،"),
 (32.5,35.2,"public programmes and potential partners.","والبرامج العامة، والشركاء المحتملون."),
 (35.2,38.3,"Explain the display method, technical requirements,","اشرح طريقة العرض، والمتطلبات التقنية،"),
 (38.3,41.5,"transportation, insurance and security.","والنقل، والتأمين، والأمن."),
 (41.5,44.5,"Add the budget, possible income or funding sources","أضِف الميزانية، ومصادر الدخل أو التمويل الممكنة،"),
 (44.5,46.7,"and any uncertainties.","وأي عوامل غير مؤكدة."),
 (46.7,49.4,"Finish with the marketing or sales strategy,","واختم باستراتيجية التسويق أو المبيعات،"),
 (49.4,53.1,"execution timeline, responsibility for each task,","والجدول الزمني للتنفيذ، ومسؤولية كل مهمة،"),
 (53.1,55.4,"key decision points, major risks","ونقاط القرار الرئيسية، والمخاطر الكبرى،"),
 (55.4,57.8,"and how those risks will be reduced.","وكيف سيتم الحدّ منها."),
 (57.8,61.4,"A proposal turns a curatorial idea into a project","المقترح يحوّل الفكرة القيّمية إلى مشروع"),
 (61.4,65.23,"that others can understand, evaluate and support.","يستطيع الآخرون فهمه وتقييمه ودعمه."),
]
