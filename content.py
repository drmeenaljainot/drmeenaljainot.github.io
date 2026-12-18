"""Page copy for msquareclinic.com. Plain facts only; clinical wording should be reviewed by Dr. Meenal Jain before launch."""

# Order matters: it is the order of links in menus and footers.
SERVICES = {
    "speech-therapy": {
        "name": "Speech and Language Therapy",
        "short": "Speech therapy",
        "h1": "Speech and Language Therapy for Children",
        "answer": "Speech and language therapy helps children who are late to start talking, are hard to understand, find it difficult to follow or use language, or need support with feeding and oral skills.",
        "includes": ["Speech therapy", "Language and communication therapy", "Oral placement therapy", "Group sessions"],
        "signs": [
            "Few or no words when other children the same age are speaking",
            "Speech that family members and teachers find hard to understand",
            "Difficulty following instructions or answering questions",
            "Limited eye contact or back-and-forth interaction when communicating",
            "Trouble with chewing, drooling or tongue and lip movement",
        ],
        "approach": "Each child starts with an assessment of how they understand and use language, how clearly they speak and how they communicate with others. Sessions are built around play and daily routines, and parents are shown what to practise at home so progress continues between visits.",
        "faq": [
            ("When should I get my child's speech checked?", "If you are worried about how your child talks, understands or interacts, an assessment is a reasonable next step. You do not need to wait for a school or paediatrician referral to ask for an opinion."),
            ("What happens in a first speech therapy session?", "The therapist talks with the parents, observes the child at play and checks understanding, speech sounds and communication. You leave with a clear picture of your child's needs and a suggested plan."),
        ],
        "legacy": [],
    },
    "occupational-therapy": {
        "name": "Occupational Therapy",
        "short": "Occupational therapy",
        "h1": "Occupational Therapy for Children",
        "answer": "Paediatric occupational therapy helps children build the movement, sensory and daily-living skills they need to play, learn, dress, eat and take part at school.",
        "includes": ["Sensory integration", "Gross motor skills", "Fine motor skills", "Physical exercises", "Group therapies"],
        "signs": [
            "Clumsiness, frequent falls or difficulty with balance and coordination",
            "Trouble holding a pencil, using scissors or fastening buttons",
            "Strong reactions to sounds, textures, movement or crowds",
            "Seeking constant movement or avoiding it altogether",
            "Difficulty settling to sit, focus and finish tasks",
        ],
        "approach": "Therapy is play-based and goal-led. The therapist looks at movement, hand skills and how the child handles sensory input, then plans activities that build one skill at a time. Parents get simple routines to carry the work into home and school.",
        "faq": [
            ("What is sensory integration therapy?", "It uses structured movement, touch and play activities to help a child respond more comfortably to sensory input such as sound, texture and motion."),
            ("Can occupational therapy help with handwriting?", "Yes. Handwriting depends on posture, hand strength, grip and coordination, which an occupational therapist can assess and build."),
        ],
        "legacy": ["occupational-therapy-2"],
    },
    "special-education": {
        "name": "Special Education",
        "short": "Special education",
        "h1": "Special Education for Children",
        "answer": "Special education sessions give children one-to-one or small-group teaching that is matched to how they learn, including readiness for school, pre-writing and writing.",
        "includes": ["Educational sessions", "Pre-writing and writing programs", "Art and craft activities", "Yoga: individual and group classes"],
        "signs": [
            "Difficulty keeping up with reading, writing or number work in class",
            "Not yet ready for school routines such as sitting, listening and turn-taking",
            "Mixing up letters or struggling to start writing",
            "Needing instructions repeated many times",
            "Low confidence about learning",
        ],
        "approach": "Sessions use short, structured activities with plenty of hands-on materials. Goals are set with the family and shared with the child's school where the family wishes, so classroom and therapy support point the same way.",
        "faq": [
            ("Is special education only for children in a special school?", "No. Many children attend mainstream school and come for extra sessions that build the skills they need to keep up."),
            ("Do you work with schools?", "M SQUARE has school collaborations and can coordinate goals with a child's school with the family's agreement."),
        ],
        "legacy": [],
    },
    "behaviour-therapy": {
        "name": "Behaviour Therapy (ABA)",
        "short": "Behaviour therapy",
        "h1": "Behaviour Therapy (ABA) for Children",
        "answer": "Behaviour therapy, including ABA, teaches children useful skills and reduces behaviours that get in the way of learning and family life, using clear routines and positive reinforcement.",
        "includes": ["Behaviour therapy and ABA", "Parent counselling"],
        "signs": [
            "Frequent meltdowns, aggression or self-injury",
            "Difficulty following routines or transitioning between activities",
            "Limited play, social or communication skills",
            "Behaviours that make school or outings hard for the family",
        ],
        "approach": "The therapist first works out what a behaviour is achieving for the child, then teaches a more helpful alternative and rewards it. Parent counselling is part of the plan, so the same approach is used at home.",
        "faq": [
            ("Is ABA the same as behaviour therapy?", "ABA, applied behaviour analysis, is one form of behaviour therapy. A plan can combine it with speech and occupational therapy."),
            ("Do parents take part?", "Yes. Parent counselling is a core part of the programme, because consistency at home helps new skills last."),
        ],
        "legacy": [],
    },
}

# Conditions pages are written in the next phase (existing URLs kept): autism-spectrum-disorder, adhd,
# cerebral-palsy, sensory-issues, learning-difficulties, handwriting-therapy, eeip.

HOME_FAQ = [
    ("Where is M SQUARE located in Gurgaon?", "M SQUARE: Mind and Mobility has centres in Sector 48 (Vipul World, Sohna Road), Sector 91 (DLF Garden City) and Sector 46, Gurgaon."),
    ("What therapies does M SQUARE offer for children?", "Speech and language therapy, occupational therapy, special education, behaviour therapy (ABA), yoga and parent counselling, plus an early intervention program."),
    ("What are the clinic timings?", "Monday to Friday 9:30 AM to 7:00 PM and Saturday 10:00 AM to 2:00 PM. Sunday is closed. The early intervention program runs Monday to Friday, 9:30 AM to 1:00 PM."),
    ("How do I book an appointment?", "Call +91 94191 66920 or email admin@msquareclinic.com."),
]


# Short educational pages for conditions. The old site had no text for these; wording is general, non-diagnostic and
# should be reviewed by Dr. Meenal Jain. "services" are keys of SERVICES.
CONDITIONS = {
    "adhd": {
        "name": "ADHD", "h1": "ADHD Support for Children in Gurgaon",
        "answer": "ADHD (attention deficit hyperactivity disorder) is a neurodevelopmental condition that can make it harder for a child to focus, sit still and control impulses. Therapy can help children build the skills to manage attention, behaviour and daily routines.",
        "signs": ["Trouble staying focused on tasks or play", "Very high activity or difficulty sitting still", "Acting before thinking or interrupting often", "Difficulty finishing homework or following multi-step instructions", "Forgetting or losing things regularly"],
        "help": "A diagnosis of ADHD is made by a doctor, such as a paediatrician or child psychiatrist. At M SQUARE, therapists assess how attention, sensory needs and self-regulation affect your child at home and school, then build routines and strategies, with guidance for parents and teachers.",
        "services": ["occupational-therapy", "behaviour-therapy", "special-education"],
    },
    "cerebral-palsy": {
        "name": "Cerebral Palsy", "h1": "Cerebral Palsy Therapy for Children in Gurgaon",
        "answer": "Cerebral palsy is a group of conditions that affect movement, posture and muscle control, caused by differences in early brain development. Therapy supports movement, daily skills, communication and independence.",
        "signs": ["Delayed rolling, sitting, crawling or walking", "Stiff or very floppy muscles", "Difficulty with balance, coordination or hand use", "Trouble with feeding, chewing or swallowing", "Delayed or unclear speech"],
        "help": "Every child with cerebral palsy has different needs. After an assessment, the team sets goals with the family, such as sitting balance, hand skills, self-care and communication, and teaches parents positioning and handling at home. Medical care stays with your child's doctor.",
        "services": ["occupational-therapy", "speech-therapy", "special-education"],
    },
    "sensory-issues": {
        "name": "Sensory Processing", "h1": "Sensory Processing Support for Children in Gurgaon",
        "answer": "Some children react very strongly, or very little, to sound, touch, movement or taste. Sensory integration therapy helps them respond more comfortably so they can play, eat, learn and rest.",
        "signs": ["Covering ears or distress at loud or sudden sounds", "Refusing certain clothes, textures or foods", "Constantly seeking movement, crashing or jumping", "Avoiding messy play or being touched", "Difficulty calming down or settling to sleep"],
        "help": "An occupational therapist observes how your child handles sensory input, then uses structured play, movement and routines to build tolerance and regulation. Parents learn what to adjust at home and school.",
        "services": ["occupational-therapy", "behaviour-therapy"],
    },
    "learning-difficulties": {
        "name": "Learning Difficulties", "h1": "Learning Difficulty Support for Children in Gurgaon",
        "answer": "Learning difficulties affect how a child reads, writes, spells or works with numbers, even when they are bright and trying hard. Early, targeted support can build skills and confidence.",
        "signs": ["Trouble learning letters, sounds or number facts", "Reversing letters or losing place when reading", "Slow, tiring or messy writing", "Difficulty remembering instructions or sequences", "Avoiding schoolwork or low confidence about learning"],
        "help": "A formal diagnosis comes from a qualified assessment. At M SQUARE, special educators and occupational therapists work on foundation skills such as attention, visual and motor skills, reading and writing readiness, and share strategies with the child's school.",
        "services": ["special-education", "occupational-therapy"],
    },
    "handwriting-therapy": {
        "name": "Handwriting", "h1": "Handwriting Therapy for Children in Gurgaon",
        "answer": "Handwriting needs posture, grip, hand strength, coordination and visual skills working together. Handwriting therapy finds which of these is holding a child back and builds them step by step.",
        "signs": ["Holding the pencil awkwardly or pressing too hard or too lightly", "Tiring quickly when writing", "Letters of uneven size, spacing or shape", "Slow copying from the board", "Avoiding writing tasks"],
        "help": "An occupational therapist assesses grip, hand strength, posture and pre-writing skills, then uses play and short, structured practice to improve them. Special education sessions can add writing programs and pre-writing activities.",
        "services": ["occupational-therapy", "special-education"],
    },
}
