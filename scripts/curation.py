"""Omega-written curation for Rhyme Time. Everything here is our own writing, not the book's.
Severity levels follow the Omega Home Library skip-list pattern:
  none: nothing flagged
  low: a passing old word, a bump or a scolding told as a joke; no note
  medium: a note for the grown-up comes first (hurt, death, a child or animal treated harshly)
  high: a note comes first and the rhyme waits for "Read it"; families may skip these with a one-line summary
  no: never shown in family mode (this bot is always in family mode), so it never enters the plan
"""

# Rhyme numbers follow the order of the 1916 book (1 to 305).
NO = {
    83: "A nonsense line in it sounds like a racial slur when read aloud.",
    268: "It is built on an old insult about Welsh people and ends with violence.",
}

HIGH = {
    9: ("This old warning rhyme says three children drowned after sliding on the ice, and tells parents to keep children safe at home. Many families wait until children are older.",
        "An old warning rhyme about children sliding on ice that wasn't safe, telling everyone to keep off thin ice."),
    172: ("This rhyme lists an old woman's three sons: one hanged, one drowned and one lost. It is a grim old joke, not meant for little ones.",
          "A grim old rhyme about an old woman whose three sons were all lost to her."),
    297: ("The whole rhyme is about a robin killed with a bow and arrow, with his blood, his grave and his funeral. Many families save it for older children.",
          "All the birds and animals help with Cock Robin's funeral, and every bird is sad."),
}

MEDIUM = {
    19: "This old song mentions young men who might do a girl harm, play tricks on her family and kiss her sister. It stays light, but you know your child best.",
    39: "Solomon Grundy is born, marries, gets ill, dies and is buried in one week. It is a gentle way to meet the idea of a life, but it does mention dying.",
    44: "Polly's mother whips her for spoiling her clothes. You might say that grown-ups today don't hit children when they make a mess.",
    54: "A tailor shoots at a crow with a bow and hits his own pig through the heart. It is meant as a joke.",
    58: "A man scratches his eyes out in a bramble bush and then scratches them back in. It is a nonsense joke, but it can worry some little ones.",
    59: "Georgy Porgy kisses girls who don't want it and makes them cry. A good moment to say we always ask before a hug or a kiss.",
    68: "The farmer's wife cuts off the mice's tails with a knife. It is a very old favorite, but some little ones find it upsetting.",
    70: "A man shoots a duck through the head to cook it. The drake gets away at the end.",
    86: "The goose throws an old man down the stairs. You might say that pushing anyone is never okay.",
    108: "An old man kisses a young woman and pays her with a cracked coin. It is old-fashioned and you may prefer to skip it.",
    148: "A peddler cuts an old woman's skirts while she sleeps, and she no longer knows who she is. It is a nonsense story, but it is about a stranger doing something unkind.",
    168: "Tom steals a pig and is beaten for it. You might say grown-ups today don't hit children, and that taking things isn't okay.",
    181: "A lady whips and slashes a borrowed pony. The rhyme is on the pony's side.",
    193: "Two cats fight until nothing is left of them but nails and tail tips. It is a joke about quarreling.",
    194: "This short rhyme is about a kind old man who has died.",
    197: "The ladybird is told her house is on fire and her children are gone, all but one.",
    232: "Peter keeps his wife shut in a pumpkin shell. You might say that in a family nobody gets shut away.",
    257: "The speaker makes fun of a man's legs and trips him up. A good moment to say we never trip people or tease how they look.",
    275: "The old woman whips all her children before bed. You might say grown-ups today don't hit children.",
    280: "A bachelor goes to town to buy a wife, and she falls when the wheelbarrow breaks. It is an old joke from a very different time.",
    291: "A boy tries to drown a cat in a well, and another boy pulls her out. The rhyme says it was naughty.",
}

LOW = {40, 65, 73, 87, 95, 135, 141, 147, 150, 174, 198, 209, 228, 235, 253, 279}

# Best-loved rhymes come first in the usual order; the rest follow in the book's order.
FAVORITES_FIRST = [
    2, 3, 16, 20, 27, 69, 78, 80, 99, 126, 128, 298, 62, 57,
    92, 139, 175, 179, 208, 210, 240, 241, 242, 250, 299, 296, 87, 1,
    40, 81, 114, 167, 237, 243, 49, 110, 34, 236, 305, 269, 216, 104,
    18, 75, 202, 245, 288, 233, 66, 214, 6, 53, 151, 300, 234, 47,
    213, 304, 134, 283, 50,
]
