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


CONDITIONS.update({
    "speech-delay": {
        "name": "Speech Delay", "h1": "Speech Delay and Late Talkers in Gurgaon",
        "answer": "A child with a speech or language delay says fewer words, or is harder to understand, than most children of the same age. Many late talkers catch up with early help, so checking sooner is better than waiting.",
        "signs": ["Few or no words by 18 months, or no two-word phrases by 2 years", "Not pointing, waving or responding when called", "Speech that is hard for family to understand after age 3", "Difficulty following simple instructions", "Frustration or tantrums when unable to communicate"],
        "help": "A speech and language therapist checks understanding, speaking, sounds and social communication, then sets goals with the family. Sessions use play, and parents are shown simple activities for daily routines. A hearing check is often advised as part of the first steps.",
        "services": ["speech-therapy", "special-education"],
    },
    "developmental-delay": {
        "name": "Developmental Delay", "h1": "Developmental Delay Support for Children in Gurgaon",
        "answer": "Developmental delay means a child is taking longer than expected to reach milestones in movement, speech, thinking, play or self-care. Early support helps children build these skills sooner.",
        "signs": ["Late sitting, crawling or walking", "Few words or limited understanding for their age", "Difficulty with play, attention or following routines", "Trouble feeding or dressing independently", "Falling behind children of the same age in several areas"],
        "help": "A multidisciplinary assessment looks at movement, communication, play and daily skills together. The team then builds one plan across occupational therapy, speech therapy and special education, and trains parents to carry it into home routines.",
        "services": ["occupational-therapy", "speech-therapy", "special-education"],
    },
    "oral-motor-and-feeding": {
        "name": "Oral Motor and Feeding", "h1": "Oral Motor and Feeding Therapy for Children in Gurgaon",
        "answer": "Some children find it hard to chew, swallow, drink or move their lips and tongue for speech. Oral motor and feeding therapy builds these muscle skills and helps children accept a wider range of foods.",
        "signs": ["Drooling beyond the usual age", "Gagging, coughing or choking on foods or drinks", "Very limited foods or refusing certain textures", "Difficulty chewing or keeping food in the mouth", "Unclear speech linked to weak lip or tongue movement"],
        "help": "Speech and language therapists and occupational therapists look at muscle strength, coordination and sensory responses to food. Therapy uses gradual, play-based exercises and mealtime strategies for parents. Any medical cause is for your child's doctor to assess.",
        "services": ["speech-therapy", "occupational-therapy"],
    },
    "early-intervention": {
        "name": "Early Intervention", "h1": "Early Intervention for Young Children in Gurgaon",
        "answer": "Early intervention is therapy and learning support for children under about six who show developmental delays. The brain learns fastest in the early years, so starting early often leads to better progress.",
        "signs": ["Missing milestones for movement, speech or play", "Limited eye contact or response to their name", "Difficulty with attention, sitting or following routines", "Strong reactions to sound, touch or change", "Not ready for preschool routines such as sitting in a group"],
        "help": "M SQUARE combines speech therapy, occupational therapy and special education for young children, and runs an Extended Early Intervention Program (EEIP) for ages 3 to 5 that builds school readiness, play skills and self-care.",
        "services": ["speech-therapy", "occupational-therapy", "special-education"],
    },
})


SERVICES["physiotherapy"] = {
    "name": "Child Physiotherapy",
    "short": "Child physiotherapy",
    "h1": "Child Physiotherapy (Paediatric Physiotherapy) for Children",
    "answer": "Child physiotherapy helps children who are late to sit, crawl or walk, have weak or stiff muscles, poor balance or coordination, or need support with movement after a neurological condition such as cerebral palsy.",
    "includes": ["Movement and milestone therapy", "Strength, balance and coordination training", "Gait and walking practice", "Posture and positioning guidance for parents"],
    "signs": [
        "Late sitting, crawling, standing or walking",
        "Muscles that feel very stiff or very floppy",
        "Frequent falls, clumsiness or poor balance",
        "Walking on toes or an uneven way of walking",
        "Tiring quickly during play compared with other children",
    ],
    "approach": "Each child starts with an assessment of movement, strength, balance and posture. Sessions use games, equipment such as therapy balls and parallel bars, and practice of everyday movements, and parents are shown exercises and safe positioning to continue at home. Medical care stays with your child's doctor.",
    "faq": [
        ["When should a child see a physiotherapist?", "If your child is late reaching movement milestones, walks unusually, falls often or has very stiff or floppy muscles, an assessment is a reasonable step. Your paediatrician can also refer you."],
        ["How is child physiotherapy different from adult physiotherapy?", "Child physiotherapy is built around play and development. Goals follow the milestones a child is working towards, and parents are trained so practice continues at home."],
    ],
    "legacy": [],
}
for _k in ("cerebral-palsy", "developmental-delay"):
    if "physiotherapy" not in CONDITIONS[_k]["services"]:
        CONDITIONS[_k]["services"].insert(0, "physiotherapy")


SERVICES["occupational-therapy"]["seo_title"] = "Occupational Therapy Centre in Gurgaon for Children | M SQUARE"
SERVICES["occupational-therapy"]["therapist"] = ("Occupational therapist in Gurgaon", "Our occupational therapists in Gurgaon work with children, and the team is led by Dr. Meenal Jain, a senior occupational therapist with a Master of Occupational Therapy in Neurology and more than 15 years of experience. Sessions are available at our Sector 48, Sector 91 and Sector 46 centres.")
SERVICES["speech-therapy"]["seo_title"] = "Speech Therapy Centre in Gurgaon for Children | M SQUARE"
SERVICES["speech-therapy"]["therapist"] = ("Speech therapist in Gurgaon", "Our speech and language therapists in Gurgaon work with children on speech sounds, language, communication and feeding. Every child starts with an assessment, and sessions are available at our Sector 48, Sector 91 and Sector 46 centres.")
