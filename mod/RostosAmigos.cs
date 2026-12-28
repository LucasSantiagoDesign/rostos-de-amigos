// RostosAmigos - troca a cabeca de um jogador pelo rosto de um amigo (so visual, nao muda save nem rede).
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;
using BepInEx;
using BepInEx.Logging;
using HarmonyLib;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using CC;
using PcStore.Player;
using PcStore.Shop;

namespace RostosAmigos
{
    class Rosto
    {
        public string Nome;
        public Dictionary<string, Mesh> Malhas = new Dictionary<string, Mesh>();
        public Texture2D Pele, Oculos;
        public Color? Olho;
        public int Tom = 1;
        public Material Armacao;
        public bool TemOculos
        {
            get
            {
                return Malhas.ContainsKey("Glasses_LOD0");
            }
        }
    }

    // guarda o que foi trocado em cada personagem, para poder desfazer
    class RostoEstado : MonoBehaviour
    {
        public string Aplicado = "";
        public Dictionary<SkinnedMeshRenderer, Mesh> Originais = new Dictionary<SkinnedMeshRenderer, Mesh>();
        public List<Action> Desfazer = new List<Action>();
        public void Restaurar()
        {
            foreach (var p in Originais) if (p.Key != null) p.Key.sharedMesh = p.Value;
            foreach (var a in Desfazer) a();
            Originais.Clear();
            Desfazer.Clear();
            Aplicado = "";
        }
    }

    [BepInPlugin("rostosamigos", "Rostos de Amigos", "1.3.0")]
    public class Plugin : BaseUnityPlugin
    {
        internal static ManualLogSource Log;
        internal static string Pasta;
        static readonly Dictionary<string, Rosto> cache = new Dictionary<string, Rosto>(StringComparer.OrdinalIgnoreCase);
        static readonly Dictionary<string, string> mapa = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        internal static string eu = "";
        internal static bool Provador;
        internal static string Forcado;
        static readonly FieldInfo fDisplayed = AccessTools.Field(typeof(PlayerWardrobe), "displayed");
        static string aviso = "";
        static float avisoAte, proximo;
        static DateTime cfgData;
        bool testando;
        static string Cfg
        {
            get
            {
                return Path.Combine(Pasta, "rostos.txt");
            }
        }

        void Awake()
        {
            Log = Logger;
            Pasta = Path.GetDirectoryName(Info.Location);
            LerCfg();
            var h = new Harmony("rostosamigos");
            h.PatchAll(typeof(Remendos));
            try
            {
                h.PatchAll(typeof(Botoes));
            }
            catch (Exception e)
            {
                Log.LogWarning("Sem botoes no guarda-roupa (o F8 continua): " + e.Message);
            }
            Log.LogInfo("Pronto. eu=" + eu + ", nomes=" + mapa.Count + ", rostos=" + string.Join(", ", Rostos().ToArray()));
        }

        internal static List<string> Rostos()
        {
            return Directory.GetDirectories(Pasta).Where(d => File.Exists(Path.Combine(d, "malha.bin"))).Select(d => Path.GetFileName(d)).OrderBy(x => x).ToList();
        }

        void LerCfg()
        {
            try
            {
                if (!File.Exists(Cfg)) return;
                cfgData = File.GetLastWriteTimeUtc(Cfg);
                mapa.Clear();
                eu = "";
                foreach (var l0 in File.ReadAllLines(Cfg, Encoding.UTF8))
                {
                    var l = l0.Trim();
                    if (l.Length == 0 || l[0] == '#') continue;
                    int i = l.LastIndexOf('=');
                    if (i < 1) continue;
                    string k = l.Substring(0, i).Trim(), v = l.Substring(i + 1).Trim();
                    if (v.Equals("nenhum", StringComparison.OrdinalIgnoreCase)) v = "";
                    if (k.Equals("eu", StringComparison.OrdinalIgnoreCase)) eu = v;
                    else mapa[k] = v;
                }
            }
            catch (Exception e)
            {
                Log.LogWarning("rostos.txt: " + e.Message);
            }
        }

        static void SalvarEu()
        {
            try
            {
                var ls = File.Exists(Cfg) ? File.ReadAllLines(Cfg, Encoding.UTF8).ToList() : new List<string>();
                string n = "eu = " + (eu == "" ? "nenhum" : eu);
                bool ok = false;
                for (int i = 0; i < ls.Count; i++)
                {
                    var t = ls[i].Trim();
                    int j = t.IndexOf('=');
                    if (j > 0 && t[0] != '#' && t.Substring(0, j).Trim().Equals("eu", StringComparison.OrdinalIgnoreCase))
                    {
                        ls[i] = n;
                        ok = true;
                    }
                }
                if (!ok) ls.Add(n);
                File.WriteAllLines(Cfg, ls.ToArray(), new UTF8Encoding(true));
                cfgData = File.GetLastWriteTimeUtc(Cfg);
            }
            catch (Exception e)
            {
                Log.LogWarning("Nao salvou rostos.txt: " + e.Message);
            }
        }

        // troca o rosto do proprio jogador: guarda em rostos.txt, atualiza o personagem e a tela do guarda-roupa
        internal static void Escolher(string nome)
        {
            eu = nome;
            SalvarEu();
            proximo = 0;
            Botoes.Atualizar();
        }

        internal static string RostoDe(PlayerWardrobe w)
        {
            if (w == null) return "";
            bool meu = false;
            string nome = "", r;
            try
            {
                meu = w.Object != null && w.Object.IsValid && w.HasStateAuthority;
                nome = (w.DisplayName ?? "").Trim();
            }
            catch
            {
            }
            if (meu) return eu;
            return nome.Length > 0 && mapa.TryGetValue(nome, out r) ? r : "";
        }

        internal static string RostoDo(CharacterCustomization c)
        {
            if (Forcado != null) return Forcado;
            if (c == null) return "";
            var w = c.GetComponentInParent<PlayerWardrobe>(true);
            if (w != null) return RostoDe(w);
            return Provador ? eu : "";
        }

        void Update()
        {
            if (!testando && File.Exists(Path.Combine(Pasta, "teste.txt")))
            {
                testando = true;
                StartCoroutine(File.ReadAllText(Path.Combine(Pasta, "teste.txt")).Trim() == "botoes" ? Teste.Botoes(this) : Teste.Rodar(this));
            }
            var k = Keyboard.current;
            if (k != null && k.f8Key.wasPressedThisFrame)
            {
                var l = Rostos();
                l.Insert(0, "");
                int i = l.FindIndex(x => x.Equals(eu, StringComparison.OrdinalIgnoreCase));
                Escolher(l[(i + 1) % l.Count]);
                aviso = "Meu rosto: " + (eu == "" ? "normal do jogo" : eu);
                avisoAte = Time.unscaledTime + 3;
            }
            if (Time.unscaledTime < proximo) return;
            proximo = Time.unscaledTime + 1;
            try
            {
                if (File.Exists(Cfg) && File.GetLastWriteTimeUtc(Cfg) != cfgData) LerCfg();
                foreach (var w in UnityEngine.Object.FindObjectsByType<PlayerWardrobe>())
                {
                    var c = w.Character;
                    if (c == null) continue;
                    var e = c.GetComponent<RostoEstado>();
                    string tem = e == null ? "" : e.Aplicado, quer = RostoDe(w);
                    if (w.UsesFemaleBody || (quer != "" && Carregar(quer) == null)) quer = "";
                    if (!tem.Equals(quer, StringComparison.OrdinalIgnoreCase)) fDisplayed.SetValue(w, null); // o proprio jogo reaplica o visual
                }
            }
            catch (Exception e)
            {
                Log.LogWarning(e.Message);
                proximo = Time.unscaledTime + 10;
            }
        }

        void OnGUI()
        {
            if (Time.unscaledTime > avisoAte) return;
            var s = new GUIStyle(GUI.skin.box);
            s.fontSize = 20;
            s.alignment = TextAnchor.MiddleCenter;
            GUI.Box(new Rect(Screen.width / 2 - 200, 40, 400, 44), aviso, s);
        }

        internal static Rosto Carregar(string nome)
        {
            Rosto r;
            if (cache.TryGetValue(nome, out r)) return r;
            cache[nome] = null;
            try
            {
                string d = Path.Combine(Pasta, Path.GetFileName(nome));
                r = new Rosto();
                r.Nome = nome;
                using (var b = new BinaryReader(File.OpenRead(Path.Combine(d, "malha.bin"))))
                {
                    if (Encoding.ASCII.GetString(b.ReadBytes(8)) != "ROSTO1\0\0") throw new Exception("malha.bin invalido");
                    int q = b.ReadInt32();
                    for (int i = 0; i < q; i++)
                    {
                        var m = LerMalha(b);
                        m.Key.hideFlags = HideFlags.HideAndDontSave;
                        r.Malhas[m.Value] = m.Key;
                    }
                }
                var t = new Texture2D(2, 2, TextureFormat.RGBA32, true, false);
                if (!ImageConversion.LoadImage(t, File.ReadAllBytes(Path.Combine(d, "pele.png")), false)) throw new Exception("pele.png invalida");
                t.Compress(true);
                t.wrapMode = TextureWrapMode.Repeat;
                t.anisoLevel = 4;
                t.name = "Pele_" + nome;
                t.hideFlags = HideFlags.HideAndDontSave;
                t.Apply(false, true);
                r.Pele = t;
                string o = Path.Combine(d, "olho.txt");
                if (File.Exists(o))
                {
                    var p = File.ReadAllText(o).Split(new[] { ' ', ';', '\r', '\n', '\t' }, StringSplitOptions.RemoveEmptyEntries).Select(x => float.Parse(x, System.Globalization.CultureInfo.InvariantCulture)).ToArray();
                    r.Olho = new Color(p[0], p[1], p[2], 0);
                }
                string tm = Path.Combine(d, "tom.txt");
                int nt;
                if (File.Exists(tm) && int.TryParse(File.ReadAllText(tm).Trim(), out nt) && nt >= 0 && nt <= 2) r.Tom = nt; // tom de pele do jogo: 0 claro, 1 medio, 2 moreno
                string g = Path.Combine(d, "oculos.png");
                if (File.Exists(g))
                {
                    var tg = new Texture2D(2, 2, TextureFormat.RGBA32, true, false);
                    if (ImageConversion.LoadImage(tg, File.ReadAllBytes(g), false))
                    {
                        tg.wrapMode = TextureWrapMode.Clamp;
                        tg.name = "Oculos_" + nome;
                        tg.hideFlags = HideFlags.HideAndDontSave;
                        r.Oculos = tg;
                    }
                }
                cache[nome] = r;
                Log.LogInfo("Rosto carregado: " + nome + " (" + r.Malhas.Count + " malhas)");
                return r;
            }
            catch (Exception e)
            {
                Log.LogError("Rosto '" + nome + "' nao carregou: " + e.Message);
                return null;
            }
        }

        static string Txt(BinaryReader b)
        {
            return Encoding.UTF8.GetString(b.ReadBytes(b.ReadInt32()));
        }
        static KeyValuePair<Mesh, string> LerMalha(BinaryReader b)
        {
            string nome = Txt(b);
            int n = b.ReadInt32(), sub = b.ReadInt32(), nb = b.ReadInt32();
            Func<float> f = b.ReadSingle;
            var v = new Vector3[n];
            var nn = new Vector3[n];
            var tg = new Vector4[n];
            var uv = new Vector2[n];
            var bw = new BoneWeight[n];
            for (int i = 0; i < n; i++)
            {
                float x = f(), y = f(), z = f();
                v[i] = new Vector3(x, y, z);
            }
            for (int i = 0; i < n; i++)
            {
                float x = f(), y = f(), z = f();
                nn[i] = new Vector3(x, y, z);
            }
            for (int i = 0; i < n; i++)
            {
                float x = f(), y = f(), z = f(), w = f();
                tg[i] = new Vector4(x, y, z, w);
            }
            for (int i = 0; i < n; i++)
            {
                float x = f(), y = f();
                uv[i] = new Vector2(x, y);
            }
            for (int i = 0; i < n; i++)
            {
                bw[i].boneIndex0 = b.ReadInt32();
                bw[i].boneIndex1 = b.ReadInt32();
                bw[i].boneIndex2 = b.ReadInt32();
                bw[i].boneIndex3 = b.ReadInt32();
            }
            for (int i = 0; i < n; i++)
            {
                bw[i].weight0 = f();
                bw[i].weight1 = f();
                bw[i].weight2 = f();
                bw[i].weight3 = f();
            }
            var bp = new Matrix4x4[nb];
            for (int i = 0; i < nb; i++) for (int l = 0; l < 4; l++) for (int c = 0; c < 4; c++) bp[i][l, c] = f();
            var m = new Mesh();
            m.name = nome;
            m.vertices = v;
            m.normals = nn;
            m.tangents = tg;
            m.uv = uv;
            m.boneWeights = bw;
            m.bindposes = bp;
            m.subMeshCount = sub;
            for (int s = 0; s < sub; s++)
            {
                int q = b.ReadInt32();
                var t = new int[q];
                for (int i = 0; i < q; i++) t[i] = b.ReadInt32();
                m.SetTriangles(t, s, false);
            }
            m.RecalculateBounds();
            // mesmos nomes de ajustes do jogo, porem vazios: os controles do jogo continuam validos sem deformar o rosto
            var z0 = new Vector3[n];
            int k = b.ReadInt32();
            for (int i = 0; i < k; i++) m.AddBlendShapeFrame(Txt(b), 100f, z0, null, null);
            return new KeyValuePair<Mesh, string>(m, nome);
        }

        internal static void Vestir(CharacterCustomization c, string nome)
        {
            var e = c.GetComponent<RostoEstado>();
            if (e != null) e.Restaurar();
            if (string.IsNullOrEmpty(nome)) return;
            var r = Carregar(nome);
            if (r == null) return;
            if (e == null) e = c.gameObject.AddComponent<RostoEstado>();
            int q = 0;
            foreach (var s in c.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                var o = s.sharedMesh;
                if (o == null) continue;
                Mesh nova;
                string on = o.name.Replace("(Clone)", "").Replace(" Instance", "").Trim();
                if (!r.Malhas.TryGetValue(on, out nova))
                {
                    Zerar(s, o);
                    continue;
                }
                if (nova.bindposes.Length != s.bones.Length || nova.subMeshCount != o.subMeshCount)
                {
                    Log.LogWarning(on + ": estrutura diferente (ossos " + s.bones.Length + "/" + nova.bindposes.Length + "), mantida a original");
                    continue;
                }
                e.Originais[s] = o;
                var lb = s.localBounds;
                s.sharedMesh = nova;
                s.localBounds = lb;
                q++;
                if (on.StartsWith("Glasses"))
                {
                    PintarOculos(s, r, e);
                    continue;
                }
                if (on.Contains("Head")) foreach (var m in s.materials) Pintar(m, r, e);
            }
            e.Aplicado = nome;
            Log.LogInfo("Rosto '" + nome + "' aplicado em " + c.name + " (" + q + " malhas)");
        }

        // submalha 0 = lente (vidro do jogo, quase transparente), 1 = armacao (textura do amigo)
        static void PintarOculos(SkinnedMeshRenderer s, Rosto r, RostoEstado e)
        {
            var antes = s.sharedMaterials;
            if (antes.Length != 2) return;
            if (r.Armacao == null)
            {
                var sh = Shader.Find("Universal Render Pipeline/Lit");
                if (sh == null) Log.LogWarning("Sem URP/Lit: a armacao usa o material do jogo");
                var m = sh != null ? new Material(sh) : new Material(antes[1]);
                m.name = "Armacao_" + r.Nome;
                m.hideFlags = HideFlags.HideAndDontSave;
                if (r.Oculos != null) foreach (var p in new[] { "_BaseMap", "_MainTex", "_Base_Color" }) if (m.HasProperty(p)) m.SetTexture(p, r.Oculos);
                if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
                if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", .5f);
                if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", 0);
                r.Armacao = m;
            }
            var lente = new Material(antes[0]);
            foreach (var p in new[] { "_BaseColor", "_Color", "_Tint" }) if (lente.HasProperty(p))
            {
                var c = lente.GetColor(p);
                c.a = .05f;
                lente.SetColor(p, c);
            }
            s.sharedMaterials = new[] { lente, r.Armacao };
            e.Desfazer.Add(delegate
            {
                if (s != null) s.sharedMaterials = antes;
                if (lente != null) UnityEngine.Object.Destroy(lente);
            });
        }

        // o cabelo tambem tem os formatos de cabeca do jogo; o rosto novo parte da cabeca neutra
        static void Zerar(SkinnedMeshRenderer s, Mesh o)
        {
            for (int i = 0; i < o.blendShapeCount; i++)
            {
                string n = o.GetBlendShapeName(i);
                if (n.Contains("shp_head") || n.Contains(".mod_")) s.SetBlendShapeWeight(i, 0);
            }
        }

        static void Pintar(Material m, Rosto r, RostoEstado e)
        {
            if (m == null) return;
            if (m.HasProperty("_Color_Map"))
            {
                var a = m.GetTexture("_Color_Map");
                e.Desfazer.Add(delegate
                {
                    if (m != null) m.SetTexture("_Color_Map", a);
                });
                m.SetTexture("_Color_Map", r.Pele);
                Num(m, "_Eyebrow_Strand_Alpha", 0, e);
                Num(m, "_Eyebrow_Shadow_Alpha", 0, e);
            }
            if (m.HasProperty("_Iris") && r.Olho.HasValue)
            {
                Cor(m, "_Eye_Color", r.Olho.Value, e);
                Cor(m, "_Eye_Color_Inner", r.Olho.Value, e);
            }
        }
        static void Num(Material m, string p, float v, RostoEstado e)
        {
            if (!m.HasProperty(p)) return;
            float a = m.GetFloat(p);
            e.Desfazer.Add(delegate
            {
                if (m != null) m.SetFloat(p, a);
            });
            m.SetFloat(p, v);
        }
        static void Cor(Material m, string p, Color v, RostoEstado e)
        {
            if (!m.HasProperty(p)) return;
            Color a = m.GetColor(p);
            e.Desfazer.Add(delegate
            {
                if (m != null) m.SetColor(p, a);
            });
            v.a = a.a;
            m.SetColor(p, v);
        }
    }

    static class Remendos
    {
        // copia do visual com o tom de pele do amigo e sem barba do jogo (a barba ja esta na textura); o visual salvo nao muda
        [HarmonyPatch(typeof(WardrobeVisual), "Apply"), HarmonyPrefix]
        static void Antes(CharacterCustomization __0, ref WardrobeLook __1, out string __state)
        {
            __state = "";
            try
            {
                if (__0 == null || __1 == null) return;
                var e = __0.GetComponent<RostoEstado>();
                if (e != null) e.Restaurar();
                if (__1.Body != 0) return;
                string r = Plugin.RostoDo(__0);
                if (string.IsNullOrEmpty(r) || Plugin.Carregar(r) == null) return;
                var l = __1.Clone();
                l.Skin = Plugin.Carregar(r).Tom;
                l.Beard = 0;
                if (Plugin.Carregar(r).TemOculos) l.Glasses = 1;
                __1 = l;
                __state = r;
            }
            catch (Exception x)
            {
                Plugin.Log.LogError(x);
            }
        }
        [HarmonyPatch(typeof(WardrobeVisual), "Apply"), HarmonyPostfix]
        static void Depois(CharacterCustomization __0, string __state)
        {
            try
            {
                if (!string.IsNullOrEmpty(__state)) Plugin.Vestir(__0, __state);
            }
            catch (Exception x)
            {
                Plugin.Log.LogError(x);
            }
        }
        [HarmonyPatch(typeof(CharacterWardrobeApp), "UpdatePreview"), HarmonyPrefix]
        static void P1()
        {
            Plugin.Provador = true;
        }
        [HarmonyPatch(typeof(CharacterWardrobeApp), "UpdatePreview"), HarmonyFinalizer]
        static void P2()
        {
            Plugin.Provador = false;
        }
    }

    // botoes com o nome das pessoas no topo da aba de aparencia do guarda-roupa (menu e computador da loja)
    static class Botoes
    {
        static readonly Type W = typeof(CharacterWardrobeApp);
        static readonly FieldInfo fChoices = AccessTools.Field(W, "choices"), fPage = AccessTools.Field(W, "page"), fSection = AccessTools.Field(W, "section"), fDraft = AccessTools.Field(W, "draft"), fPend = AccessTools.Field(W, "pendingPreview"), fNext = AccessTools.Field(W, "nextPreview");
        static readonly MethodInfo mRect = AccessTools.Method(W, "Rect"), mText = AccessTools.Method(W, "Text"), mButton = AccessTools.Method(W, "Button"), mDraw = AccessTools.Method(W, "DrawChoices"), mMuted = AccessTools.Method(W, "get_Muted"), mTab = AccessTools.Method(AccessTools.TypeByName("PcStore.Shop.TerminalUi+Desktop"), "Tab");
        const int Colunas = 4;
        const float Altura = 52, Vao = 8;

        [HarmonyPatch(typeof(CharacterWardrobeApp), "Choice"), HarmonyPrefix]
        static void Antes(CharacterWardrobeApp __instance, ref float __0, string __1)
        {
            if (__1 != "Body") return;
            try
            {
                if ((int)fPage.GetValue(__instance) == 0 && (int)fSection.GetValue(__instance) == 0) Desenhar(__instance, ref __0);
            }
            catch (Exception e)
            {
                Plugin.Log.LogError("Botoes de rosto: " + e);
            }
        }

        static TMPro.TMP_Text Texto(CharacterWardrobeApp a, Transform pai, string nome, string s, float tam, float y, float alt, bool negrito)
        {
            return (TMPro.TMP_Text)mText.Invoke(a, new object[] { pai, nome, s, tam, new Vector2(0, -y), new Vector2(-16, alt), negrito });
        }

        static void Desenhar(CharacterWardrobeApp a, ref float y)
        {
            var nomes = Plugin.Rostos();
            if (nomes.Count == 0) return;
            nomes.Insert(0, "");
            var pai = (RectTransform)fChoices.GetValue(a);
            bool masc = ((WardrobeLook)fDraft.GetValue(a)).Body == 0;
            int sel = Math.Max(0, nomes.FindIndex(x => x.Equals(Plugin.eu, StringComparison.OrdinalIgnoreCase)));
            Texto(a, pai, "Rosto de amigo label", "Rosto de amigo", 20, y, 32, true);
            y += 40;
            for (int i = 0; i < nomes.Count; i += Colunas)
            {
                var linha = (RectTransform)mRect.Invoke(a, new object[] { "Rosto de amigo linha " + i / Colunas, pai, new Vector2(0, 1), Vector2.one, new Vector2(0, -y - Altura), new Vector2(-16, -y) });
                for (int c = 0; c < Colunas && i + c < nomes.Count; c++)
                {
                    string n = nomes[i + c];
                    var b = (Button)mButton.Invoke(a, new object[] { linha, "Rosto " + (n == "" ? "Normal" : n), n == "" ? "Normal" : n, new Vector2(c / (float)Colunas, 0), new Vector2((c + 1) / (float)Colunas, 1), new UnityEngine.Events.UnityAction(delegate { Plugin.Escolher(n); }) });
                    var rt = (RectTransform)b.transform;
                    rt.offsetMin = new Vector2(c == 0 ? 0 : Vao / 2, 0);
                    rt.offsetMax = new Vector2(c == Colunas - 1 ? 0 : -Vao / 2, 0);
                    mTab.Invoke(null, new object[] { b, masc && i + c == sel });
                    b.interactable = masc;
                }
                y += Altura + Vao;
            }
            string dica = !masc ? "Os rostos dos amigos só funcionam no corpo masculino." : sel > 0 ? "Pele, barba e formato do rosto vêm do amigo. A troca vale na hora." : "";
            if (dica != "")
            {
                var t = Texto(a, pai, "Rosto de amigo dica", dica, 18, y, 28, false);
                t.color = (Color)mMuted.Invoke(a, null);
                y += 32;
            }
            y += 20;
        }

        internal static void Atualizar()
        {
            try
            {
                foreach (var a in UnityEngine.Object.FindObjectsByType<CharacterWardrobeApp>()) if (fDraft.GetValue(a) != null)
                {
                    mDraw.Invoke(a, null);
                    fPend.SetValue(a, true);
                    fNext.SetValue(a, 0f);
                }
            }
            catch (Exception e)
            {
                Plugin.Log.LogWarning("Guarda-roupa nao atualizou: " + e.Message);
            }
        }
    }

    // so roda se existir teste.txt: fotografa o personagem no menu e fecha o jogo. Nao abre save nem partida.
    static class Teste
    {
        public static IEnumerator Rodar(Plugin p)
        {
            yield return new WaitForSecondsRealtime(12);
            string d = Path.Combine(Plugin.Pasta, "teste");
            Directory.CreateDirectory(d);
            GameObject g = null, cam = null, sol = null;
            string erro = null;
            CharacterCustomization c = null;
            Camera k = null;
            RenderTexture rt = null;
            try
            {
                g = UnityEngine.Object.Instantiate(Resources.Load<GameObject>("Human_Male"), new Vector3(0, -500, 0), Quaternion.identity);
                c = g.GetComponent<CharacterCustomization>();
                c.Autoload = false;
                c.LoadAsync = false;
                c.UI = null;
                sol = new GameObject("sol");
                var s = sol.AddComponent<Light>();
                s.type = LightType.Directional;
                s.intensity = 1.6f;
                s.color = new Color(1, .98f, .95f);
                cam = new GameObject("cam");
                k = cam.AddComponent<Camera>();
                k.fieldOfView = 16;
                k.nearClipPlane = .05f;
                k.farClipPlane = 20;
                k.clearFlags = CameraClearFlags.SolidColor;
                k.backgroundColor = new Color(.36f, .36f, .37f);
                rt = new RenderTexture(900, 900, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
                rt.antiAliasing = 4;
                k.targetTexture = rt;
            }
            catch (Exception e)
            {
                erro = e.ToString();
            }
            if (erro == null) foreach (var f0 in new[] { "" }.Concat(Plugin.Rostos()).Concat(new[] { "volta" }))
            {
                string f = f0 == "volta" ? "" : f0;
                try
                {
                    Plugin.Forcado = f;
                    var l = new WardrobeLook();
                    l.Hair = 4;
                    l.Top = 0;
                    l.TopColour = 1;
                    WardrobeVisual.Apply(c, l);
                    if (f != "") Relato(c);
                }
                catch (Exception e)
                {
                    erro = e.ToString();
                }
                if (erro != null) break;
                yield return new WaitForSecondsRealtime(.7f);
                var lg = g.GetComponentInChildren<LODGroup>();
                Transform cab = g.GetComponentsInChildren<Transform>().FirstOrDefault(t => t.name.ToLower().EndsWith("head"));
                Vector3 al = cab != null ? cab.position + Vector3.up * .06f : g.transform.position + Vector3.up * 1.65f;
                Plugin.Log.LogInfo("TESTE cabeca " + (cab != null ? cab.name + " " + (cab.position - g.transform.position) : "?"));
                foreach (var v in new[] { new[] { 0, 0 }, new[] { 40, 0 }, new[] { -40, 0 }, new[] { 90, 0 }, new[] { 0, 1 }, new[] { 0, 2 }, new[] { 0, 3 }, new[] { 25, 9 }, new[] { 180, 0 }, new[] { 135, 0 } })
                {
                    if (lg != null) lg.ForceLOD(v[1] == 9 ? 0 : v[1]);
                    var q = Quaternion.Euler(0, v[0], 0);
                    Vector3 fr = q * g.transform.forward;
                    float dist = v[1] == 9 ? 3.4f : 1.35f;
                    cam.transform.position = al + fr * dist + (v[1] == 9 ? Vector3.down * .15f : Vector3.zero);
                    cam.transform.rotation = Quaternion.LookRotation(-fr);
                    sol.transform.rotation = Quaternion.LookRotation(q * Quaternion.Euler(0, 30, 0) * -g.transform.forward + Vector3.down * .6f);
                    for (int i = 0; i < 4; i++) yield return new WaitForEndOfFrame();
                    var a = RenderTexture.active;
                    RenderTexture.active = rt;
                    var t = new Texture2D(900, 900, TextureFormat.RGB24, false);
                    t.ReadPixels(new Rect(0, 0, 900, 900), 0, 0);
                    t.Apply();
                    RenderTexture.active = a;
                    File.WriteAllBytes(Path.Combine(d, (f0 == "" ? "jogo" : f0) + "_" + v[0] + "_lod" + v[1] + ".png"), ImageConversion.EncodeToPNG(t));
                }
            }
            if (erro == null)
            {
                try
                {
                    var fe = UnityEngine.Object.Instantiate(Resources.Load<GameObject>("Human_Female"), new Vector3(5, -500, 0), Quaternion.identity).GetComponent<CharacterCustomization>();
                    fe.Autoload = false;
                    fe.LoadAsync = false;
                    fe.UI = null;
                    Plugin.Forcado = Plugin.Rostos().FirstOrDefault() ?? "";
                    var l = new WardrobeLook();
                    l.Body = 1;
                    WardrobeVisual.Apply(fe, l);
                    Plugin.Log.LogInfo("TESTE corpo feminino mantido=" + (fe.GetComponent<RostoEstado>() == null || fe.GetComponent<RostoEstado>().Aplicado == ""));
                }
                catch (Exception e)
                {
                    erro = e.ToString();
                }
            }
            if (erro != null) Plugin.Log.LogError("TESTE " + erro);
            Plugin.Forcado = null;
            Plugin.Log.LogInfo("TESTE fim");
            yield return new WaitForSecondsRealtime(3);
            Application.Quit();
        }
        // teste.txt com "botoes": abre o guarda-roupa do menu, clica nos botoes de rosto e fotografa a tela. Nunca salva o visual; rostos.txt volta ao que era.
        public static IEnumerator Botoes(Plugin p)
        {
            string d = Path.Combine(Plugin.Pasta, "teste"), cfg = Path.Combine(Plugin.Pasta, "rostos.txt");
            Directory.CreateDirectory(d);
            var antes = File.ReadAllBytes(cfg);
            StoreSessionMenu menu = null;
            float ate = Time.unscaledTime + 30;
            while (Time.unscaledTime < ate && ((menu = UnityEngine.Object.FindAnyObjectByType<StoreSessionMenu>()) == null || Time.unscaledTime < 14)) yield return null;
            AccessTools.Method(typeof(StoreSessionMenu), "ShowCharacter").Invoke(menu, null);
            yield return new WaitForSecondsRealtime(3);
            yield return Foto(d, "0_aberto");
            int n = 1;
            foreach (var b in new[] { "Rosto Normal" }.Concat(Plugin.Rostos().Select(x => "Rosto " + x)).Concat(new[] { "Next Body", "Previous Body", "Torso tab?", "Head tab?" }))
            {
                Clicar(b);
                yield return new WaitForSecondsRealtime(1.8f);
                var app = UnityEngine.Object.FindAnyObjectByType<CharacterWardrobeApp>();
                var c = app.PreviewCharacter;
                var e = c == null ? null : c.GetComponent<RostoEstado>();
                Plugin.Log.LogInfo("TESTE depois de '" + b + "': eu='" + Plugin.eu + "' no boneco='" + (e == null ? "" : e.Aplicado) + "' semSalvar=" + app.HasUnsavedChanges + " arquivo=" + File.ReadAllLines(cfg).FirstOrDefault(x => x.StartsWith("eu")));
                yield return Foto(d, n++ + "_" + b.Replace(" ", "").Replace("?", ""));
            }
            File.WriteAllBytes(cfg, antes);
            Plugin.Log.LogInfo("TESTE fim");
            yield return new WaitForSecondsRealtime(1);
            Application.Quit();
        }
        static IEnumerator Foto(string d, string nome)
        {
            yield return new WaitForEndOfFrame();
            var t = new Texture2D(Screen.width, Screen.height, TextureFormat.RGB24, false);
            t.ReadPixels(new Rect(0, 0, Screen.width, Screen.height), 0, 0);
            t.Apply();
            File.WriteAllBytes(Path.Combine(d, nome + ".png"), ImageConversion.EncodeToPNG(t));
        }
        // clique pelo mesmo caminho do mouse: so vale se o botao estiver visivel e nada cobrir ele
        static void Clicar(string nome)
        {
            var app = UnityEngine.Object.FindAnyObjectByType<CharacterWardrobeApp>();
            string alvo = nome.TrimEnd('?');
            var b = nome.EndsWith("?") ? (Button)AccessTools.Field(typeof(CharacterWardrobeApp), alvo == "Torso tab" ? "torsoTab" : "headTab").GetValue(app) : app.GetComponentsInChildren<Button>().FirstOrDefault(x => x.name == alvo);
            if (b == null)
            {
                Plugin.Log.LogError("TESTE sem botao " + nome);
                return;
            }
            var cv = b.GetComponentInParent<Canvas>().rootCanvas;
            var rt = (RectTransform)b.transform;
            var ev = new PointerEventData(EventSystem.current);
            ev.button = PointerEventData.InputButton.Left;
            ev.position = RectTransformUtility.WorldToScreenPoint(cv.renderMode == RenderMode.ScreenSpaceOverlay ? null : cv.worldCamera, rt.TransformPoint(rt.rect.center));
            var l = new List<RaycastResult>();
            EventSystem.current.RaycastAll(ev, l);
            var tocado = l.Count == 0 ? null : l[0].gameObject.GetComponentInParent<Button>();
            Plugin.Log.LogInfo("TESTE clique em '" + nome + "' " + ev.position + " acertou=" + (tocado == b) + " ativo=" + b.interactable);
            if (tocado != null) ExecuteEvents.Execute(tocado.gameObject, ev, ExecuteEvents.pointerClickHandler);
        }
        static void Relato(CharacterCustomization c)
        {
            foreach (var s in c.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                Plugin.Log.LogInfo("TESTE " + s.name + " ativo=" + s.gameObject.activeInHierarchy + " malha=" + (s.sharedMesh ? s.sharedMesh.name + " v" + s.sharedMesh.vertexCount : "-") + " mats=" + string.Join(",", s.sharedMaterials.Select(m => m ? m.name + "(" + m.shader.name + ")" : "-").ToArray()));
                if (s.name.Contains("Head")) foreach (var m in s.sharedMaterials) if (m && m.HasProperty("_Color_Map")) Plugin.Log.LogInfo("TESTE   pele=" + m.GetTexture("_Color_Map").name + " tinta=" + m.GetColor("_Skin_Tint") + " cab=" + (m.GetTexture("_Hair_Shadow_Map") ? m.GetTexture("_Hair_Shadow_Map").name : "-") + " barba=" + (m.GetTexture("_Facial_Hair_Shadow_Map") ? m.GetTexture("_Facial_Hair_Shadow_Map").name : "-"));
            }
        }
    }
}
