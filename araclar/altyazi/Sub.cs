using System;
namespace ApotheonTR
{
    // Apotheon acilis videosu (opening_720p) icin Turkce altyazi katmani.
    // Videodaki Ingilizce yazi 720p'de y=675..693 araliginda; ustundeki seritle ortulur.
    public static class Sub
    {
        static readonly double[] S = { 1.1, 5.1, 10.6, 15.1, 19.1, 22.6, 25.2, 28.6, 33.0, 37.0, 40.3 };
        static readonly double[] E = { 4.4, 9.5, 14.0, 18.5, 22.4, 25.3, 28.0, 31.0, 36.5, 40.3, 43.4 };
        static readonly string[] T = {
            "Tanrılar seni terk etti.",
            "Bir zamanlar verdikleri sevgi, artık yok.",
            "Deniz, yalnızca su veriyor.",
            "Ormanlar, yalnızca rüzgar veriyor.",
            "Toprak, yalnızca toz veriyor.",
            "Öğle vakti gökyüzü bile...",
            "...yalnızca alacakaranlık veriyor.",
            "Ve çobanları gidince...",
            "...koyunlar kurtlara yem olur.",
            "Olimpos'un armağanları olmadan...",
            "...karanlığa gömülürsün."
        };
        const double TextFade = 0.6, CoverPad = 0.1, CoverFade = 0.25;
        static string current = "";

        public static string Text() { return current; }

        // Zirh ve silah yukseltme turu adlari (enum adi -> Turkce). Kod sonucu ilk harf + kalan.ToLower() olarak
        // kullaniyor; bu yuzden kucuk harfli Turkce ad donduruluyor (buyuk I harfi yok).
        public static string Tur(string s)
        {
            switch (s)
            {
                case "HEAD": return "Ba\u015f";
                case "TORSO": return "G\u00f6vde";
                case "ARMS": return "Kollar";
                case "LEGS": return "Bacaklar";
                case "AXE": return "Balta";
                case "BLADE": return "B\u0131\u00e7ak";
                case "BOW": return "Yay";
                case "CLUB": return "Sopa";
                case "SPEAR": return "M\u0131zrak";
                default: return s ?? "";
            }
        }

        static float Clamp01(double v) { return (float)(v < 0 ? 0 : (v > 1 ? 1 : v)); }

        // Sonuc: null = cizilecek bir sey yok. Aksi halde:
        // [0..3] hedef serit (x,y,w,h), [4..7] kaynak serit (x,y,w,h, doku koordinati),
        // [8] serit alfa, [9] yazi alfa, [10] olcek, [11] yazi merkez x, [12] yazi merkez y, [13] golge kaymasi
        public static float[] Frame(double t, string video, int vx, int vy, int vw, int vh, int tw, int th)
        {
            if (video == null || video.IndexOf("opening", StringComparison.OrdinalIgnoreCase) < 0) return null;
            if (vw <= 0 || vh <= 0 || tw <= 0 || th <= 0) return null;
            float cover = 0, text = 0; string s = null;
            for (int i = 0; i < S.Length; i++)
            {
                double a = S[i] - CoverPad, b = E[i] + CoverPad;
                float c = Math.Min(Clamp01((t - (a - CoverFade)) / CoverFade), Clamp01(((b + CoverFade) - t) / CoverFade));
                if (c > cover) cover = c;
                float x = Math.Min(Clamp01((t - S[i]) / TextFade), Clamp01((E[i] - t) / TextFade));
                if (x > text) { text = x; s = T[i]; }
            }
            if (cover <= 0) return null;
            current = s ?? "";
            if (s == null) text = 0;
            double k = vh / 720.0, kt = th / 720.0;
            int dy0 = vy + (int)Math.Round(667 * k), dy1 = vy + (int)Math.Round(701 * k);
            int sy0 = (int)Math.Round(646 * kt), sy1 = (int)Math.Round(664 * kt);
            return new float[] {
                vx, dy0, vw, Math.Max(1, dy1 - dy0),
                0, sy0, tw, Math.Max(1, sy1 - sy0),
                cover, text, (float)(0.555 * k),
                vx + vw / 2f, (float)(vy + 684 * k), (float)(2 * k)
            };
        }
    }
}
